// plant.h - a pretend dishwasher: water, heat, dirt and drying.
// It switches on whatever the real firmware (cycle.h) asks for.
// Physics matches design/calc.py. Lines marked ASSUMED are guesses to replace with your measurements.
#pragma once
#include "../firmware/dishwasher/cycle.h"

// small maths so this also builds as WebAssembly with no libraries
static double xexp(double x) { int n = (int)(x / 0.6931471805599453 + (x < 0 ? -.5 : .5)); x -= n * 0.6931471805599453;
  double s = 1, t = 1; for (int i = 1; i < 14; i++) { t *= x / i; s += t; } while (n > 0) { s *= 2; n--; } while (n < 0) { s /= 2; n++; } return s; }
static double xlog(double x) { int n = 0; while (x > 1.5) { x /= 2; n++; } while (x < .75) { x *= 2; n--; }
  double y = (x - 1) / (x + 1), y2 = y * y, t = y, s = 0; for (int i = 1; i < 30; i += 2) { s += t / i; t *= y2; } return 2 * s + n * 0.6931471805599453; }
static double p67(double x) { return x <= 1e-9 ? 0 : xexp(.67 * xlog(x)); }
static double humid(double T, double rh) { double e = rh * 610.94 * xexp(17.625 * T / (T + 243.04)); return .622 * e / (101325 - e); }  // kg/kg

struct Plant {
  // things you can change
  double wash_L = 7.6, jug_L = 3.8, tap_C = 49, room_C = 21, rh = .5;
  double film_g = 12, bead_g = 10;     // ASSUMED water left on the dishes after draining. Weigh yours in week 1.
  double drain_lpm = 9.1, fill_lpm = 9.4, h_air = 8, cfm = 65;   // ASSUMED
  bool drain_blocked = false, leak = false, wash_pump_dead = false, float_stuck_up = false, float_stuck_down = false, fan_dead = false;
  bool lid = true, button = false;
  // state
  Cycle cycle; Outputs out = {}; uint32_t boot = 0, now = 0;
  double tub = 0, jug = 0, Tw = 21, Td = 21, soil = 100, det = 0, film = 0, bead = 0, tray = 0, sink = 0; bool was_wet = false, wet = false;

  static constexpr double C_dish = 4.70, C_tub = 6.44, CW = 4.15, FLOOR = .17127, AREA = 1.41, IN_AIR = .95;     // C_tub = tub + rack
  double HEEL = .35;                   // ASSUMED litres the drain pump cannot reach
  double depth() const { double v = tub - (out.wash && !wash_pump_dead ? IN_AIR : 0); return v <= .05 ? 0 : v / FLOOR + 12.7; }   // mm, deep end
  void load() { cycle = Cycle(); boot = now; out = Outputs(); soil = 100; film = bead = 0; tray = sink = 0; wet = was_wet = false;
    tub = wash_L; jug = jug_L; det = wash_L > 0 ? 1 : 0; double Tj = tap_C - 1.5;
    Tw = Td = (tub * CW * Tj + (C_dish + C_tub) * room_C) / (tub * CW + C_dish + C_tub); if (tub < .1) Td = room_C; }

  void tick(uint32_t ms) {                       // call with 20..100 ms
    now += ms; double dt = ms / 1000.0;
    if (!lid) { cycle = Cycle(); boot = now; out = Outputs(); }          // lid open = no 12 V at all
    else {
      Inputs in; in.button = button;
      in.water = float_stuck_up ? true : float_stuck_down ? false : depth() >= 28;
      out = cycle.step(in, now - boot);
    }
    bool spraying = out.wash && !wash_pump_dead && tub > 1.5;
    if (leak && tub > 0) { double d = .05 * dt; if (d > tub) d = tub; tub -= d; tray += d; }                                 // 3 L/min
    if (out.drain && !drain_blocked && tub > HEEL) { double d = drain_lpm / 60 * dt; if (d > tub - HEEL) d = tub - HEEL; tub -= d; sink += d; }
    if (out.fill && jug > .1) { double d = fill_lpm / 60 * dt; if (d > jug - .1) d = jug - .1;
      Tw = (tub * Tw + d * (tap_C - 2.5)) / (tub + d); det = det * tub / (tub + d); tub += d; jug -= d; }
    if (spraying) {
      double q = .8 * AREA * (Tw - Td) * dt;                             // kW per K between water and dishes
      Tw -= q / (tub * CW + C_tub); Td += q / C_dish;
      soil *= 1 - dt * .0173 * xexp(.0693 * (Tw - 43)) * (det > .5 ? 1 : .3);   // ASSUMED: dirt halves every 40 s at 43 C
      wet = true; film = 60; bead = bead_g;
    } else if (wet && film > film_g) { film -= (film - film_g * .99) * dt / 12; if (film < film_g) film = film_g; }         // dripping
    if (tub > .1) Tw -= (.0054 * (Tw - room_C) + (spraying ? .10 : .02)) * dt / (tub * CW + C_tub);
    double hot = .0025 * (Td - room_C) * dt; if (!out.fan) Td -= hot / C_dish;
    if (out.fan && !fan_dead && (film > .01 || bead > .01)) {
      double hm = h_air / 1007 / .9, ma = cfm * 4.72e-4 * 1.19, Af = AREA * p67(film / film_g), Ab = .06 * AREA * p67(bead / bead_g);
      double k = hm * (Af + Ab), we = (ma * humid(room_C, rh) + k * humid(Td, 1)) / (ma + k), e = k * (humid(Td, 1) - we);
      double G = h_air * AREA / 1007, Ta = room_C + (Td - room_C) * G / (ma + G);
      Td += (-e * 2400 - h_air * AREA * (Td - Ta) / 1000) * dt / C_dish;
      double s = Af / (Af + Ab); film -= e * 1000 * s * dt; bead -= e * 1000 * (1 - s) * dt; if (film < 0) film = 0; if (bead < 0) bead = 0;
    }
  }
  double wetness() const { return film + bead; }
};
