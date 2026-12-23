#include <cstdlib>
#include <cstring>
// test_cycle.cpp - runs the real firmware state machine against the pretend dishwasher.
//   python3 sim/build.py          builds and runs everything
//   sim/out/test_cycle trace      prints one normal cycle, second by second (CSV)
//   sim/out/test_cycle dry        prints the drying what-if table
#include <random>
#include <stdio.h>
#include <string.h>
#include <functional>
#include "plant.h"

struct Rig {
  Plant p; Cycle c; Outputs out = {}; float t = 0; int beeps = 0, broken = 0;
  State last = IDLE; float entered[16] = {};
  std::function<void(Rig&)> script = [](Rig&) {};    // called every tick: people and faults

  void tick() {
    const float dt = 0.05f;
    script(*this);
    out = c.tick(p.sense(), 50);
    // The three promises in cycle.h, checked on every single tick.
    int on = out.wash + out.drain + out.rinse + out.fan;
    if (on > 1) { if (!broken++) printf("    BROKEN: two motors on in %s\n", state_name(c.state)); }
    if (on && !p.lid_closed) { if (!broken++) printf("    BROKEN: motor on with lid open in %s\n", state_name(c.state)); }
    uint32_t most = 1000UL * (out.fan ? c.set.dry_s : out.wash ? (c.set.wash_s > c.set.rinse_s ? c.set.wash_s : c.set.rinse_s) : out.rinse ? c.set.fill_s : c.set.drain_max_s + c.set.drain_tail_s);
    if (on && c.in_state_ms > most + 1000) { if (!broken++) printf("    BROKEN: motor on too long in %s\n", state_name(c.state)); }
    p.step(out, dt);
    t += dt;
    if (c.state != last) { entered[c.state] = t; last = c.state; }
  }
  void run(float s) { for (float e = t + s; t < e;) tick(); }
  bool until(State s, float limit) { for (float e = t + limit; t < e && c.state != s;) tick(); return c.state == s; }
  void press(float s = 0.2f) { p.button = true; run(s); p.button = false; run(0.1f); }
  void load() { p.pour(); run(1); }
};

int passed = 0, failed = 0;
#define CHECK(x) do { if (!(x)) { ok = false; printf("    failed: %s  (line %d)\n", #x, __LINE__); } } while (0)
void test(const char* name, std::function<void(Rig&, bool&)> f) {
  Rig r; bool ok = true; f(r, ok); CHECK(r.broken == 0);
  printf("%s  %s\n", ok ? "PASS" : "FAIL", name); ok ? passed++ : failed++;
}

void tests() {
  test("normal cycle reaches CLEAN, tub empty, water never colder than 36.5 C in the wash", [](Rig& r, bool& ok) {
    r.load(); r.press(); CHECK(r.c.state == WASH);
    CHECK(r.until(DRAIN_1, 300)); CHECK(r.p.water_c > 36.5f);
    CHECK(r.until(DONE, 6500)); CHECK(r.p.sump_l < 0.5f); CHECK(r.p.drained_l > 9);
  });
  test("START with an empty tub is refused (1 blink) and no motor runs", [](Rig& r, bool& ok) {
    r.press(); CHECK(r.c.state == FAULT && r.c.fault == NO_WATER); r.run(60);
  });
  test("cold, scalding, or missing probe: refused (2 blinks), then OK once fixed", [](Rig& r, bool& ok) {
    r.p.tap_c = 38; r.load(); r.press(); CHECK(r.c.fault == BAD_TEMP);
    Rig h; h.p.tap_c = 75; h.load(); h.press(); CHECK(h.c.fault == BAD_TEMP);
    Rig d; d.p.probe_dead = true; d.load(); d.press(); CHECK(d.c.fault == BAD_TEMP);
    d.p.probe_dead = false; d.press(); CHECK(d.c.state == WASH);
  });
  test("START with the lid open does nothing", [](Rig& r, bool& ok) {
    r.load(); r.p.lid_closed = false; r.press(); r.run(5); CHECK(r.c.state == IDLE);
  });
  test("lid opened in every running state: motors stop at once, resume needs lid shut AND START", [](Rig& r, bool& ok) {
    r.load(); r.press();
    for (State s : {WASH, DRAIN_1, FILL, RINSE, DRAIN_2, DRY}) {
      CHECK(r.until(s, 1500)); r.run(5); uint32_t before = r.c.in_state_ms;
      r.p.lid_closed = false; r.tick(); CHECK(r.c.state == PAUSED && !r.out.wash && !r.out.drain && !r.out.rinse && !r.out.fan);
      r.run(20); r.p.lid_closed = true; r.run(20); CHECK(r.c.state == PAUSED);
      r.press(); CHECK(r.c.state == s); CHECK(r.c.in_state_ms >= before && r.c.in_state_ms < before + 1000);
    }
    CHECK(r.until(DONE, 6500));
  });
  test("a leak during the wash stops the spray and pumps the rest into the sink", [](Rig& r, bool& ok) {
    r.p.leak_lpm = 3; r.load(); r.press(); CHECK(r.until(FAULT, 240)); CHECK(r.c.fault == LOW_WATER);
    r.tick(); CHECK(!r.out.wash && r.out.drain); r.run(60); CHECK(r.p.sump_l < 0.3f); CHECK(r.p.leaked_l < 5);
    r.run(120); CHECK(!r.out.drain);
  });
  test("blocked drain: stops after 90 s (4 blinks); clearing it and pressing START carries on", [](Rig& r, bool& ok) {
    r.p.drain_blocked = true; r.load(); r.press(); CHECK(r.until(FAULT, 500)); CHECK(r.c.fault == DRAIN_BLOCKED);
    r.run(30); CHECK(!r.out.drain); r.p.drain_blocked = false; r.press(); CHECK(r.c.state == DRAIN_1); CHECK(r.until(DONE, 6500));
  });
  test("empty rinse jug: 5 blinks; refill, press START, cycle finishes", [](Rig& r, bool& ok) {
    r.p.jug_l = 0; r.load(); r.press(); CHECK(r.until(FAULT, 600)); CHECK(r.c.fault == NO_RINSE);
    r.p.jug_l = 5; r.press(); CHECK(r.until(DONE, 6500));
  });
  test("float stuck down: refused at the start", [](Rig& r, bool& ok) {
    r.p.float_stuck_down = true; r.load(); r.press(); CHECK(r.c.fault == NO_WATER);
  });
  test("float stuck up: ends as a drain fault, never adds the rinse water on top", [](Rig& r, bool& ok) {
    r.p.float_stuck_up = true; r.load(); r.press(); CHECK(r.until(FAULT, 600)); CHECK(r.c.fault == DRAIN_BLOCKED); CHECK(r.p.jug_l == 5);
  });
  test("holding START for 3 s cancels: tub is emptied, then idle", [](Rig& r, bool& ok) {
    r.load(); r.press(); r.run(60); r.press(3.2f); CHECK(r.c.state == EMPTYING); CHECK(r.until(IDLE, 200)); CHECK(r.p.sump_l < 0.4f);
  });
  test("children hammering START mid-cycle changes nothing", [](Rig& r, bool& ok) {
    r.load(); r.press(); for (int i = 0; i < 100; i++) { r.press(0.1f + 0.013f * i); r.run(0.3f); }
    CHECK(r.c.state == WASH); CHECK(r.until(DONE, 6500));
  });
  test("power cut mid-wash: comes back idle, everything off; hold START empties it", [](Rig& r, bool& ok) {
    r.load(); r.press(); r.run(60); r.c = Cycle(); r.run(30); CHECK(r.c.state == IDLE && !r.out.wash);
    r.press(3.2f); CHECK(r.until(IDLE, 200)); r.run(1); CHECK(r.p.sump_l < 0.4f);
  });
  test("worst water case (nothing drains, jug emptied in as well) still fits in the tub", [](Rig& r, bool& ok) {
    r.p.jug_l = 0; r.p.fill_l = 10; r.p.pour(); CHECK(r.p.depth_mm() < 85);   // rim is about 300 mm up
  });
  test("splashing float (0.5 s dips) does not cause a false leak alarm", [](Rig& r, bool& ok) {
    r.script = [](Rig& q) { q.p.float_stuck_down = q.c.state == WASH && fmodf(q.t, 3) < 0.5f; };
    r.load(); r.press(); CHECK(r.until(DONE, 6500));
  });
  test("no water, then pour and press START once: it starts", [](Rig& r, bool& ok) {
    r.press(); CHECK(r.c.fault == NO_WATER); r.load(); r.press(); CHECK(r.c.state == WASH);
  });
  test("rack lifted out early while drying: the next load gets a full wash, not just the fan", [](Rig& r, bool& ok) {
    r.load(); r.press(); CHECK(r.until(DRY, 900)); r.run(1200); r.p.lid_closed = false; r.run(300); CHECK(r.c.state == PAUSED);
    r.p.soil_g = 25; r.p.jug_l = 5; r.load(); r.p.lid_closed = true; r.press(); CHECK(r.c.state == WASH);
    CHECK(r.until(DONE, 6000)); CHECK(r.p.soil_g < 1 && r.p.jug_l < 0.1f);
  });
  test("lid left off for an hour: it starts over, so dirty dishes without water are refused", [](Rig& r, bool& ok) {
    r.load(); r.press(); CHECK(r.until(DRY, 900)); r.p.lid_closed = false; r.run(3600); CHECK(r.c.state == IDLE);
    r.p.lid_closed = true; r.press(); CHECK(r.c.fault == NO_WATER);
  });
  test("lid opened in the second drain, dishes swapped an hour later: never called CLEAN; emptied, then a full wash", [](Rig& r, bool& ok) {
    r.load(); r.press(); CHECK(r.until(DRAIN_2, 900)); r.run(20); r.p.lid_closed = false; r.run(3600);
    r.p.soil_g = 25; r.p.jug_l = 5; r.load(); r.p.lid_closed = true; r.press(); CHECK(r.c.fault == BAD_TEMP);   // old cold water left in the tub
    r.press(3.2f); CHECK(r.until(IDLE, 200)); r.load(); r.press(); CHECK(r.c.state == WASH); CHECK(r.until(DONE, 6500)); CHECK(r.p.soil_g < 1);
  });
  test("too little water (1 to 2 L) is noticed: 3 blinks, not CLEAN", [](Rig&, bool& ok) {
    for (float l : {1.0f, 1.5f, 2.0f}) { Rig q; q.load(); q.p.sump_l = l; q.press(); CHECK(q.until(FAULT, 300)); CHECK(q.c.fault == LOW_WATER || q.c.fault == NO_WATER); }
  });
  test("3 blinks, then more water poured in: it is kept, and one START washes", [](Rig& r, bool& ok) {
    r.load(); r.p.sump_l = 1.6f; r.press(); CHECK(r.until(FAULT, 240)); r.run(120); r.p.lid_closed = false; r.run(20); CHECK(!r.out.beep);
    r.load(); r.p.lid_closed = true; float l = r.p.sump_l; r.run(60); CHECK(r.p.sump_l > l - 0.1f); r.press(); CHECK(r.c.state == WASH);
  });
  test("dishes swapped during a fault or a pause of over a minute: never called CLEAN", [](Rig&, bool& ok) {
    for (State at : {DRAIN_2, RINSE, FILL, DRY}) for (bool pour : {false, true}) {
      Rig q; q.load(); q.press(); CHECK(q.until(at, 900)); q.run(at == DRY ? 1800 : 5);
      q.p.lid_closed = false; q.run(300); q.p.soil_g = 25; if (pour) q.load(); q.p.lid_closed = true; q.press();
      for (int i = 0; i < 90000 && q.c.state != DONE && q.c.state != IDLE && q.c.state != FAULT; i++) q.tick();
      CHECK(q.c.state != DONE || q.p.soil_g < 2);
    }
    Rig b; b.load(); b.press(); CHECK(b.until(DRAIN_2, 900)); b.p.drain_blocked = true; CHECK(b.until(FAULT, 200)); b.p.lid_closed = false; b.run(43200);
    b.p.soil_g = 25; b.p.drain_blocked = false; b.p.lid_closed = true; b.press(); CHECK(b.c.state == EMPTYING); CHECK(b.until(IDLE, 200));
  });
  test("lid off for 2 minutes in the wash: the water is cold by now, so START empties the tub", [](Rig& r, bool& ok) {
    r.load(); r.press(); r.run(200); r.p.lid_closed = false; r.run(120); r.p.lid_closed = true; r.press(); CHECK(r.c.state == EMPTYING); CHECK(r.until(IDLE, 200));
  });
  test("lid off for 30 seconds in the wash (a forgotten fork): it carries on", [](Rig& r, bool& ok) {
    r.load(); r.press(); r.run(100); r.p.lid_closed = false; r.run(30); r.p.lid_closed = true; r.press(); CHECK(r.c.state == WASH && r.c.in_state_ms > 90000);
  });
  test("a child taps START during a leak pump-out: it keeps pumping", [](Rig& r, bool& ok) {
    r.p.leak_lpm = 1; r.load(); r.press(); CHECK(r.until(FAULT, 240)); r.run(3); r.press(); CHECK(r.c.state == FAULT && r.out.drain);
  });
  test("lid peeked at while drying: START carries on drying", [](Rig& r, bool& ok) {
    r.load(); r.press(); CHECK(r.until(DRY, 900)); r.run(600); r.p.lid_closed = false; r.run(20); r.p.lid_closed = true; r.press(); CHECK(r.c.state == DRY); CHECK(r.c.in_state_ms > 600000);
  });
  test("welded master relay: the software still stops every motor when the lid opens", [](Rig& r, bool& ok) {
    r.p.master_welded = true; r.load(); r.press(); r.run(30); r.p.lid_closed = false; r.tick(); CHECK(!r.out.wash && r.c.state == PAUSED);
  });
  test("leak, and someone lifts the lid to look: the pump-out starts again when it is shut", [](Rig& r, bool& ok) {
    r.p.leak_lpm = 3; r.load(); r.press(); CHECK(r.until(FAULT, 240)); r.run(2); r.p.leak_lpm = 0; r.p.lid_closed = false; r.run(95); r.p.lid_closed = true; r.run(1); CHECK(r.out.drain); r.run(60); CHECK(r.p.sump_l < 0.3f);
  });
  test("scalding rinse jug: refused before it is sprayed, then pumped out", [](Rig& r, bool& ok) {
    r.load(); r.p.jug_c = 85; r.press(); CHECK(r.until(FAULT, 600)); CHECK(r.c.fault == BAD_TEMP);
    r.p.jug_l = 5; r.p.jug_c = 48; r.press(); CHECK(r.c.state == DRAIN_1); CHECK(r.until(DONE, 6000));
  });
  test("lid flickering for 1 tick at a time never leaves a motor on with the lid open", [](Rig& r, bool& ok) {
    r.script = [](Rig& q) { q.p.lid_closed = (int)(q.t * 20) % 37 != 0; }; r.load(); r.press(); r.run(120); CHECK(r.c.state == PAUSED || r.c.state == IDLE || r.c.state == WASH);
  });
  test("dead wash pump or fan is NOT detected (known gap: look through the clear tub)", [](Rig& r, bool& ok) {
    r.p.wash_dead = r.p.fan_dead = true; r.load(); r.press(); CHECK(r.until(DONE, 6500)); CHECK(r.p.soil_g > 20);
  });
}

void trace() {
  Rig r; r.load(); r.press(); float next = 0;
  printf("seconds,state,water_c,dishes_c,sump_l,depth_mm,film_on_dishes_g,soil_left_g,drained_l\n");
  while (r.c.state != DONE && r.t < 7000) {
    if (r.t >= next) { next += 5; printf("%.0f,%s,%.1f,%.1f,%.2f,%.0f,%.1f,%.1f,%.1f\n", r.t, state_name(r.c.state), r.p.water_c, r.p.g[0].temp, r.p.sump_l, r.p.depth_mm(), r.p.dish_film(), r.p.soil_g, r.p.drained_l); }
    r.tick();
  }
}

void dry_table() {
  struct { const char* n; float tap, film, air, ms, heat, rh; } T[] = {
    // air: one PC fan gives about 50 CFM (0.024 m3/s) once ducted, two about 90, a 4 in bilge blower about 100
    {"as designed: 1 PC fan, 49 C tap", 49, 50, .024f, .35f, 0, .5f},
    {"2 PC fans", 49, 50, .042f, .6f, 0, .5f},
    {"4 in bilge blower (loud)", 49, 50, .047f, .7f, 0, .5f},
    {"1 fan, dishes drain well (25 g/m2)", 49, 25, .024f, .35f, 0, .5f},
    {"1 fan, dishes drain badly (80 g/m2)", 49, 80, .024f, .35f, 0, .5f},
    {"1 fan, dry winter kitchen (30 %)", 49, 50, .024f, .35f, 0, .3f},
    {"1 fan, humid kitchen (70 %)", 49, 50, .024f, .35f, 0, .7f},
    {"1 fan, 57 C fill", 57, 50, .024f, .35f, 0, .5f},
    {"blower + 100 W heater (8 A at 12 V)", 49, 50, .047f, .7f, 100, .5f},
    {"blower + 1000 W mains heater", 57, 50, .047f, .7f, 1000, .5f}};
  printf("%-38s wash C  end C   washed min   minutes after START until 95%% dry: cutlery, plates, bowls, cups\n", "case");
  for (auto& c : T) {
    Rig r; r.c.set.max_start_c = 99; r.p.tap_c = c.tap; r.p.film_gm2 = c.film; r.p.air_m3s = c.air; r.p.air_ms = c.ms; r.p.heater_w = c.heat; r.p.room_rh = c.rh; r.c.set.dry_s = 20000;
    r.load(); r.press(); r.until(DRAIN_1, 900); float w = r.p.water_c; r.until(DRY, 900);
    float t0 = r.t, e = r.p.water_c, t[4] = {};
    for (int left = 4; r.c.state == DRY && left;) { r.tick(); for (int i = 0; i < 4; i++) if (!t[i] && r.p.g[i].film < .05f * r.p.film_gm2 * r.p.g[i].area) { t[i] = r.t; left--; } }
    printf("%-38s %5.1f  %5.1f   %6.1f     %6.0f %6.0f %6.0f %7.0f\n", c.n, w, e, t0 / 60, t[3] / 60, t[0] / 60, t[1] / 60, t[2] / 60);
  }
}

int fuzz(int seed) {   // 500 random lid, button, dish-swap, jug, drain, leak, float and probe sequences
  std::mt19937 g(seed); auto n = [&](int k) { return (int)(g() % k); }; int cleans = 0, bad = 0, rules = 0;
    for (int i = 0; i < 500; i++) {
      Rig q; q.load(); q.press();
      for (int j = 0; j < 6; j++) {
        q.run(n(3) ? n(400) : n(5000));
        if (q.c.state == DONE) { cleans++; bad += q.p.soil_g > 2; }
        switch (n(8)) {
          case 0: case 1: { bool swap = n(2); q.p.lid_closed = false; q.run(swap ? 61 + n(800) : 1 + n(900)); if (swap) { q.p.soil_g = 25; for (int k = 0; k < 4; k++) q.p.g[k].temp = 21; if (n(2)) q.load(); } q.p.lid_closed = true; q.press(); break; }
          case 2: q.p.drain_blocked = !q.p.drain_blocked; break;
          case 3: q.press(n(4) ? 0.2f : 3.2f); break;
          case 4: q.p.jug_l = n(2) ? 5 : 0; break;
          case 5: q.p.leak_lpm = q.p.leak_lpm > 0 ? 0 : 1; break;
          case 6: q.p.float_stuck_down = !q.p.float_stuck_down; break;
          case 7: q.p.probe_dead = !q.p.probe_dead; break;
        }
      }
      rules += q.broken > 0;
    }
  printf("%s  random sequences, part %d: %d of %d CLEANs were false, %d broke a motor rule\n", bad || rules || cleans < 40 ? "FAIL" : "PASS", seed, bad, cleans, rules);
  return bad || rules || cleans < 40;
}

int main(int n, char** a) {
  if (n > 2 && !strcmp(a[1], "fuzz")) return fuzz(atoi(a[2]));
  if (n > 1 && !strcmp(a[1], "trace")) { trace(); return 0; }
  if (n > 1 && !strcmp(a[1], "dry")) { dry_table(); return 0; }
  tests(); printf("%d passed, %d failed\n", passed, failed); return failed != 0;
}
