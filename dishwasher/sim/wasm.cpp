// wasm.cpp - the real firmware (cycle.h) plus the pretend dishwasher (plant.h), callable from the web page.
#include "plant.h"
#define API extern "C" __attribute__((visibility("default")))

static Plant p;
static Cycle c;
static Outputs o;
static float v[24], secs = 0;

API void reset() { p = Plant(); c = Cycle(); o = Outputs(); secs = 0; }
API void pour(float tap_c, float litres) { p.tap_c = tap_c; p.fill_l = litres; p.jug_l = litres; p.pour(); p.fill_l = 5; }
API void button(int down) { p.button = down; }
API void lid(int closed) { p.lid_closed = closed; }
API void power_cut() { c = Cycle(); }
API void fault(int which, float value) {
  switch (which) {
    case 0: p.drain_blocked = value; break;
    case 1: p.leak_lpm = value; break;
    case 2: p.probe_dead = value; break;
    case 3: p.jug_l = value ? 0 : 5; break;
    case 4: p.wash_dead = value; break;
    case 5: p.fan_dead = value; break;
  }
}
API void step(float seconds) {
  for (float t = 0; t < seconds; t += 0.05f) { o = c.tick(p.sense(), 50); p.step(o, 0.05f); secs += 0.05f; }
}
API float* read() {
  float x[] = {(float)c.state, (float)c.fault, c.in_state_ms / 1000.f, p.water_c, p.g[0].temp, p.sump_l, p.depth_mm(), p.jug_l,
               p.dish_film(), p.soil_g, p.drained_l, p.leaked_l, (float)o.wash, (float)o.drain, (float)o.rinse, (float)o.fan,
               (float)o.light, (float)o.beep, (float)p.float_up(), (float)p.lid_closed, secs, p.held_l};
  for (unsigned i = 0; i < sizeof x / sizeof *x; i++) v[i] = x[i];
  return v;
}
