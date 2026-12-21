// Run the real firmware against the pretend dishwasher.
//   build:  g++ -std=c++17 -O2 sim/main.cpp -o washsim
//   use:    ./washsim            one normal cycle, printed as it goes
//           ./washsim test       every normal and broken case, pass/fail
//           ./washsim csv        numbers once a second, for a spreadsheet
#include "plant.h"
#include <cstdio>
#include <cstring>
#include <functional>
static const char* S[] = {"IDLE","WASH","CHECK","DRAIN1","FILL","RINSE","DRAIN2","DRY","DONE","FAULT"};
static const char* F[] = {"none","no wash water","water lost","drain blocked","no rinse water"};
static void run(Plant& p, double sec, std::function<void()> each = nullptr) { for (int i = 0; i < sec * 50; i++) { p.tick(20); if (each) each(); } }
static void press(Plant& p, double sec = .3) { p.button = false; run(p, 1.5); p.button = true; run(p, sec); p.button = false; run(p, .2); }
static bool off(Plant& p) { return !p.out.wash && !p.out.drain && !p.out.fill && !p.out.fan; }

static int bad = 0;
static void check(const char* name, bool ok) { printf("%s  %s\n", ok ? "pass" : "FAIL", name); if (!ok) bad++; }

static void show(Plant& p) { printf("%5.0f s  %-6s  tub %4.1f L  jug %3.1f L  water %4.1f C  dishes %4.1f C  dirt %5.1f%%  on dishes %4.1f g\n",
  (p.now - p.boot) / 1000.0, S[p.cycle.state], p.tub, p.jug, p.Tw, p.Td, p.soil, p.wetness()); }

int main(int c, char** v) {
  if (c > 1 && !strcmp(v[1], "csv")) {
    Plant p; p.load(); press(p); puts("s,state,tub_L,jug_L,water_C,dish_C,dirt_pct,wet_g");
    for (int t = 0; t < 1000; t++) { run(p, 1); printf("%u,%s,%.2f,%.2f,%.1f,%.1f,%.2f,%.2f\n", p.now / 1000, S[p.cycle.state], p.tub, p.jug, p.Tw, p.Td, p.soil, p.wetness()); }
    return 0; }
  if (c > 1 && !strcmp(v[1], "test")) {
    { Plant p; p.load(); press(p); uint32_t t0 = p.now; int most = 0; bool order = true; State last = WASH; uint32_t done = 0;
      run(p, 1000, [&] { int n = p.out.wash + p.out.drain + p.out.fill + p.out.fan; if (n > most) most = n;
        if (p.cycle.state != last) { if (p.cycle.state != last + 1) order = false; last = p.cycle.state; if (last == DONE) done = p.now; } });
      check("normal cycle visits every step in order", order && last == DONE);
      check("normal cycle ends under 15 min", done && done - t0 < 900000);
      check("never more than one relay on (5 A supply, Nano regulator)", most == 1);
      check("all water ends in the sink", p.tray == 0 && p.tub < .4 && p.sink > 10.5); check("everything off when done", off(p)); }
    { Plant p; p.wash_L = 0; p.load(); press(p); run(p, 2); check("no wash water: refuses to start", p.cycle.fault == NO_WASH_WATER && off(p)); }
    { Plant p; p.jug_L = 0; p.load(); press(p); run(p, 600); check("rinse jug forgotten: stops, says so", p.cycle.fault == NO_RINSE_WATER && off(p));
      int beeps = 0; run(p, 3600, [&] { beeps = p.out.beep ? 0 : beeps + 1; }); check("  still beeping an hour later (dishes are soapy)", beeps < 250);
      press(p, 3.5); run(p, 300); check("  held again with the jug still empty: refuses again", p.cycle.fault == NO_RINSE_WATER && off(p));
      p.jug = 3.8; press(p, 3.5); run(p, 900); check("  jug filled, button held: rinses and finishes with the soap gone", p.cycle.state == DONE && p.det < .1); }
    { Plant p; p.drain_blocked = true; p.load(); press(p); run(p, 600); check("drain blocked: stops, rinse water stays in the jug", p.cycle.fault == DRAIN_BLOCKED && off(p) && p.jug > 3.7);
      p.drain_blocked = false; press(p, 3.5); run(p, 5); check("hold button after a fault: drains again", p.cycle.state == DRAIN1); run(p, 900); check("  ...rinses, dries and finishes with the soap gone", p.cycle.state == DONE && p.det < .1 && p.jug < .2); }
    { Plant p; p.leak = true; p.load(); press(p); run(p, 600); check("3 L/min leak: stops after the wash", p.cycle.fault == WATER_LOST && off(p)); }
    { Plant p; p.float_stuck_up = true; p.load(); press(p); run(p, 600); check("float stuck up: stops in drain", p.cycle.fault == DRAIN_BLOCKED && off(p)); }
    { Plant p; p.float_stuck_down = true; p.load(); press(p); run(p, 5); check("float stuck down: will not start", p.cycle.fault == NO_WASH_WATER && off(p)); }
    { Plant p; p.load(); press(p); run(p, 60); p.lid = false; p.tick(20); check("lid opened mid-wash: everything off at once", off(p)); run(p, 5); p.lid = true; run(p, 30); check("  lid closed again: waits for the button", p.cycle.state == IDLE && off(p));
      press(p); run(p, 900); check("  button pressed: runs a full cycle", p.cycle.state == DONE); }
    for (int st = WASH; st <= DRY; st++) { Plant p; p.load(); press(p); while (p.cycle.state != st) p.tick(20); run(p, 1); p.lid = false; p.tick(20); bool o = off(p); p.lid = true; run(p, 60);
      char n[60]; snprintf(n, 60, "power cut in %s: never resumes by itself", S[st]); check(n, o && off(p) && p.cycle.state == IDLE); }
    { Plant p; p.button = true; p.load(); p.button = true; run(p, 10); check("button jammed at power-up: does nothing", p.cycle.state == IDLE); }
    { Plant p; p.load(); press(p); run(p, 30); press(p); run(p, 1); check("button pressed mid-cycle: ignored", p.cycle.state == WASH); }
    { Plant p; p.now = p.boot = 0; p.load(); p.boot = p.now - 4294900000u; press(p); run(p, 1000); check("clock rollover at 49 days: still finishes", p.cycle.state == DONE); }
    { Plant p; p.drain_lpm /= 2; p.fill_lpm /= 2; p.load(); press(p); run(p, 1000); check("small pumps half as good as hoped: still finishes", p.cycle.state == DONE); }
    printf("%s\n", bad ? "SOMETHING FAILED" : "all passed"); return bad != 0; }
  Plant p; p.load(); press(p); State last = IDLE; int n = 0;
  run(p, 1000, [&] { if (p.cycle.state != last || n++ % 3000 == 0) { last = p.cycle.state; show(p); } });
  printf("fault: %s, water in tray %.1f L, water still on dishes %.1f g\n", F[p.cycle.fault], p.tray, p.wetness());
}
