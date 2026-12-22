// cycle.h - the whole wash cycle as one small state machine.
//
// No Arduino code in here on purpose. The same file is compiled into
//   1. the Arduino sketch      (firmware/dishwasher/dishwasher.ino)
//   2. the test simulator      (sim/test_cycle.cpp)
//   3. the animation web page  (sim/wasm.cpp)
// so what you watch and test is exactly what runs on the machine.
//
// Rules the machine always keeps (the simulator checks them every tick):
//   - at most ONE motor is on at a time
//   - every motor is off when the lid is open
//   - every motor-on state has a time limit
#pragma once
#include <stdint.h>

// ---------------- settings you may tune (seconds unless noted) ----------------
struct Settings {
  uint16_t wash_s       = 240;   // spray with detergent
  uint16_t rinse_s      = 60;    // spray with clean water
  uint16_t fill_s       = 60;    // jug pump on-time; long enough to empty the jug
  uint16_t drain_tail_s = 30;    // keep draining after the float drops
  uint16_t drain_max_s  = 90;    // float still up after this = blocked drain
  uint16_t dry_s        = 4500;  // fan on-time; cups dry last. Change it once you have checked real cups
  uint8_t  low_water_s  = 10;    // float down this long while spraying = leak
  float    min_start_c  = 42.0f; // 49 C tap water reads about 45 C once it has run over the cold rack
  float    max_start_c  = 60.0f; // hotter than this can scald and hurts the pumps
};

enum State : uint8_t {
  IDLE, WASH, DRAIN_1, FILL, RINSE, DRAIN_2, DRY, DONE,   // the normal cycle, in order
  PAUSED, EMPTYING, FAULT                                  // everything else
};

// The number is also how many times the light blinks.
enum Fault : uint8_t {
  NO_FAULT = 0,
  NO_WATER = 1,       // pressed START but the tub is empty
  BAD_TEMP = 2,       // water too cold, too hot, or the probe is unplugged (also checks the rinse water)
  LOW_WATER = 3,      // water ran low while spraying: a leak, or too little poured in
  DRAIN_BLOCKED = 4,  // tub did not empty
  NO_RINSE = 5        // rinse jug was empty
};

struct Inputs {
  bool  button;       // START button held down
  bool  lid_closed;   // true when both lid switches are pressed
  bool  float_up;     // true when there is enough water for the wash pump
  float temp_c;       // water temperature; -127 means "probe not found"
};

struct Outputs {
  bool wash, drain, rinse, fan;     // the four relays
  bool light, beep;                 // ring light in the START button, and the buzzer
};

class Cycle {
 public:
  Settings set;
  State    state = IDLE;
  Fault    fault = NO_FAULT;
  uint32_t in_state_ms = 0;   // time spent in this state, not counting pauses

  // Call this often (every 10-100 ms). dt_ms = time since the last call.
  Outputs tick(const Inputs& in, uint32_t dt_ms) {
    clock_ms_ += dt_ms;
    in_state_ms += dt_ms;
    if (!in.lid_closed) lid_open_ms_ += dt_ms;
    read_button(in.button, dt_ms);

    // Lid opened mid-cycle: stop and remember where we were. The lid switch has
    // already cut the motor power by itself; this only keeps the software honest.
    if (is_running(state) && !in.lid_closed) {
      resume_state_ = state;
      resume_ms_ = in_state_ms;
      go(PAUSED);
    }
    // Hold START for 3 s at any time = give up and pump the tub out.
    if (long_press_ && in.lid_closed && state != EMPTYING) go(EMPTYING);

    switch (state) {
      case IDLE:
        if (short_press_ && in.lid_closed) start(in);
        break;

      case WASH:
        if (leaking(in, dt_ms)) fail(LOW_WATER, IDLE);
        else if (after(set.wash_s)) go(DRAIN_1);
        break;

      case RINSE:
        if (leaking(in, dt_ms)) fail(LOW_WATER, IDLE);
        else if (after(set.rinse_s)) go(DRAIN_2);
        break;

      case DRAIN_1:
      case DRAIN_2:
      case EMPTYING:
        if (in.float_up) {
          tail_ms_ = 0;
          if (after(set.drain_max_s)) fail(DRAIN_BLOCKED, state);
        } else {
          tail_ms_ += dt_ms;
          if (tail_ms_ >= set.drain_tail_s * 1000UL)
            go(state == DRAIN_1 ? FILL : state == DRAIN_2 ? DRY : IDLE);
        }
        break;

      case FILL:
        if (after(set.fill_s)) {
          if (!in.float_up) fail(NO_RINSE, FILL);            // refill the jug, press START, it carries on
          else if (in.temp_c > set.max_start_c) fail(BAD_TEMP, DRAIN_1);   // scalding: START pumps it out, then fills again
          else go(RINSE);
        }
        break;

      case DRY:
        if (after(set.dry_s)) go(DONE);
        break;

      case DONE:                         // slow blink = CLEAN, until someone opens the lid
        if (!in.lid_closed) go(IDLE);
        break;

      case PAUSED:                       // close the lid AND press START to carry on
        if (after(600)) { go(IDLE); break; }   // open for 10 minutes: the dishes may have been swapped, so start over
        if (short_press_ && in.lid_closed) {
          if (resume_state_ == DRY && in.float_up) { start(in); break; }   // water during drying = a new load
          // Lid off for a minute: someone may have swapped the dishes. Never let that end in CLEAN.
          bool swapped = lid_open_ms_ >= SWAP_MS;
          State s = swapped && resume_state_ != WASH ? EMPTYING : resume_state_;
          uint32_t t = swapped ? 0 : resume_ms_;         // a long pause in the wash starts the wash time again
          go(s);
          in_state_ms = t;
        }
        break;

      case FAULT:
        if (fault == LOW_WATER && !in.lid_closed && !after(set.drain_max_s)) in_state_ms = 0;   // unfinished pump-out starts again when the lid is back on
        if (short_press_ && in.lid_closed && (fault != LOW_WATER || after(set.drain_max_s))) {   // never cut a leak pump-out short
          if (retry_state_ == IDLE) start(in);
          else go(lid_open_ms_ >= SWAP_MS ? EMPTYING : retry_state_);
        }
        break;
    }
    return outputs(in);
  }

  static bool is_running(State s) {
    return s == WASH || s == RINSE || s == FILL || s == DRY || is_drain(s);
  }

 private:
  uint32_t clock_ms_ = 0, resume_ms_ = 0, tail_ms_ = 0, low_ms_ = 0, held_ms_ = 0, lid_open_ms_ = 0;
  static const uint32_t SWAP_MS = 60000;
  State resume_state_ = IDLE, retry_state_ = IDLE;
  bool short_press_ = false, long_press_ = false, long_done_ = false;

  static bool is_drain(State s) { return s == DRAIN_1 || s == DRAIN_2 || s == EMPTYING; }
  bool after(uint16_t s) const { return in_state_ms >= s * 1000UL; }

  void go(State s) {
    state = s;
    in_state_ms = tail_ms_ = low_ms_ = lid_open_ms_ = 0;
    if (s != FAULT) fault = NO_FAULT;
  }
  void start(const Inputs& in) {
    if (!in.float_up) fail(NO_WATER, IDLE);
    else if (!(in.temp_c >= set.min_start_c && in.temp_c <= set.max_start_c)) fail(BAD_TEMP, IDLE);
    else go(WASH);
  }
  void fail(Fault f, State retry) { retry_state_ = retry; go(FAULT); fault = f; }

  bool leaking(const Inputs& in, uint32_t dt_ms) {
    low_ms_ = in.float_up ? 0 : low_ms_ + dt_ms;
    return low_ms_ >= set.low_water_s * 1000UL;
  }

  // Short press fires on release (50 ms - 1.5 s). Long press fires once at 3 s.
  void read_button(bool down, uint32_t dt_ms) {
    short_press_ = long_press_ = false;
    if (down) {
      held_ms_ += dt_ms;
      if (held_ms_ >= 3000 && !long_done_) { long_press_ = true; long_done_ = true; }
    } else {
      if (held_ms_ >= 50 && held_ms_ <= 1500) short_press_ = true;
      held_ms_ = 0;
      long_done_ = false;
    }
  }

  Outputs outputs(const Inputs& in) const {
    Outputs o = {};
    if (in.lid_closed) {
      o.wash  = state == WASH || state == RINSE;
      o.rinse = state == FILL;
      o.fan   = state == DRY;
      // After a leak, pump what is left into the sink instead of onto the counter.
      o.drain = is_drain(state) ||
                (state == FAULT && fault == LOW_WATER && in_state_ms < set.drain_max_s * 1000UL);
    }
    // One light:  solid = running    3 s on, 3 s off = CLEAN    fast blink = lid open, waiting
    //             N short blinks then a gap = fault N        off = idle, NOT clean
    if (state == IDLE && held_ms_ > 0 && !in.lid_closed) o.light = (clock_ms_ / 125) % 2;   // flicker: "shut the lid"
    if (is_running(state)) o.light = true;
    if (state == PAUSED)   o.light = (clock_ms_ / 250) % 2;
    if (state == DONE) {
      o.light = (in_state_ms / 3000) % 2 == 0;
      o.beep  = in_state_ms < 1500 && (in_state_ms / 250) % 2 == 0;
    }
    if (state == FAULT) {
      uint32_t slot = (clock_ms_ / 300) % (2u * fault + 4);
      o.light = slot < 2u * fault && slot % 2 == 0;
      o.beep  = o.light && in.lid_closed && in_state_ms < 10000;     // beep for 10 s, then only blink
    }
    return o;
  }
};

inline const char* state_name(State s) {
  static const char* const n[] = {"IDLE","WASH","DRAIN_1","FILL","RINSE","DRAIN_2",
                                  "DRY","DONE","PAUSED","EMPTYING","FAULT"};
  return n[s];
}
