// The same firmware and plant, for the browser. Built by sim/build.sh
#include "plant.h"
static Plant p;
extern "C" {
void load() { p.load(); }
void tick(int ms) { p.tick(ms); }
void set(int k, double v) { switch (k) {
  case 0: p.wash_L = v; break; case 1: p.jug_L = v; break; case 2: p.tap_C = v; break; case 3: p.bead_g = v; break;
  case 4: p.lid = v; break; case 5: p.button = v; break; case 6: p.drain_blocked = v; break; case 7: p.leak = v; break;
  case 8: p.float_stuck_up = v; break; case 9: p.fan_dead = v; break; case 10: p.jug = v; break; } }
double get(int k) { switch (k) {
  case 0: return p.cycle.state; case 1: return p.cycle.fault; case 2: return (p.now - p.boot) / 1000.0; case 3: return p.tub; case 4: return p.jug;
  case 5: return p.Tw; case 6: return p.Td; case 7: return p.soil; case 8: return p.film + p.bead; case 9: return p.tray; case 10: return p.sink;
  case 11: return p.out.wash | p.out.drain << 1 | p.out.fill << 2 | p.out.fan << 3 | p.out.beep << 4 | p.out.led << 5;
  case 12: return p.depth(); case 13: return (p.now - p.boot - p.cycle.since) / 1000.0; } return 0; }
}
