// cycle.h - the whole wash cycle, as one small state machine.
// No Arduino calls in here, so the simulator runs this exact file.
//
//   IDLE -> WASH -> CHECK -> DRAIN1 -> FILL -> RINSE -> DRAIN2 -> DRY -> DONE
//             any problem -> FAULT (everything off, water stays in the tub)
//
// There is no lid state: opening the lid cuts the 12 V supply to everything,
// this controller included. When the lid closes it boots again, in IDLE.
// That only works if the controller has no other power: never leave a laptop plugged in.
#pragma once
#include <stdint.h>

// ---- Times you will tune during testing (seconds) ----
const uint16_t WASH_S        = 240;
const uint16_t CHECK_S       = 5;    // pumps off, let water settle, look at float
const uint16_t DRAIN_MAX_S   = 120;  // float must drop within this, or fault
const uint16_t DRAIN_EXTRA_S = 30;   // keep draining after the float drops
const uint16_t FILL_S        = 45;   // long enough to empty the rinse jug
const uint16_t RINSE_S       = 60;
const uint16_t DRY_S         = 425;  // whole cycle: about 14 min 40 s

enum State : uint8_t { IDLE, WASH, CHECK, DRAIN1, FILL, RINSE, DRAIN2, DRY, DONE, FAULT };
enum Fault : uint8_t { NONE, NO_WASH_WATER, WATER_LOST, DRAIN_BLOCKED, NO_RINSE_WATER };  // = number of beeps

struct Inputs  { bool button; bool water; };                 // water: float is up
struct Outputs { bool wash, drain, fill, fan, beep, led; };

struct Cycle {
  State    state = IDLE;
  Fault    fault = NONE;
  uint32_t since = 0;          // when this state began (ms)
  uint32_t dropped = 0;        // when the float dropped while draining (ms), 0 = not yet
  uint32_t pressed = 0;        // when the button went down (ms)
  bool     armed = false;      // button seen released since power-up
  bool     down = false;
  bool     water = false;      // float, after ignoring ripples
  uint32_t agreed = 0;

  void go(State s, uint32_t now) { state = s; since = now; dropped = 0; }
  void fail(Fault f, uint32_t now) { fault = f; go(FAULT, now); }

  // A drain is finished DRAIN_EXTRA_S after the float drops.
  void drain(State next, bool water, uint32_t now) {
    if (water) dropped = 0;
    else if (!dropped) dropped = now ? now : 1;
    if (dropped && now - dropped >= DRAIN_EXTRA_S * 1000UL) go(next, now);
    else if (!dropped && now - since >= DRAIN_MAX_S * 1000UL) fail(DRAIN_BLOCKED, now);
  }

  // Call often (the sketch uses every 20 ms).
  Outputs step(Inputs in, uint32_t now) {
    // --- float: believe a change only after it has lasted 1 s ---
    if (in.water == water) agreed = now;
    else if (now - agreed >= 1000) { water = in.water; agreed = now; }
    in.water = water;

    // --- button: tap = start, hold 3 s = recover: drain, rinse from the jug, dry ---
    bool tap = false, hold = false;
    if (!in.button) {
      if (down && armed && now - pressed >= 50 && now - pressed < 3000) tap = true;
      armed = true; down = false;
    } else if (!down) { down = true; pressed = now; }
    else if (armed && now - pressed >= 3000) { hold = true; armed = false; }

    uint32_t t = now - since;
    switch (state) {
      case IDLE: case DONE: case FAULT:
        if (tap)  { fault = NONE; if (in.water) go(WASH, now); else fail(NO_WASH_WATER, now); }
        if (hold) { fault = NONE; go(DRAIN1, now); }
        break;
      case WASH:   if (t >= WASH_S * 1000UL) go(CHECK, now); break;
      case CHECK:  if (t >= CHECK_S * 1000UL) { if (in.water) go(DRAIN1, now); else fail(WATER_LOST, now); } break;
      case DRAIN1: drain(FILL, in.water, now); break;
      case FILL:   if (t >= FILL_S * 1000UL) { if (in.water) go(RINSE, now); else fail(NO_RINSE_WATER, now); } break;
      case RINSE:  if (t >= RINSE_S * 1000UL) go(DRAIN2, now); break;
      case DRAIN2: drain(DRY, in.water, now); break;
      case DRY:    if (t >= DRY_S * 1000UL) go(DONE, now); break;
    }

    // --- outputs depend on the state and nothing else ---
    Outputs o = {};
    o.wash  = state == WASH || state == RINSE;
    o.drain = state == DRAIN1 || state == DRAIN2;
    o.fill  = state == FILL;
    o.fan   = state == DRY;
    t = now - since;
    if (state == DONE)  o.beep = t < 1000;                                   // one long beep
    if (state == FAULT) o.beep = (t % 4000) < fault * 500UL && (t % 500) < 200;   // until someone comes
    o.led = state == IDLE ? false : state == DONE ? true
          : state == FAULT ? (t % 300) < 150 : (t % 2000) < 1000;            // slow blink = running
    return o;
  }
};
