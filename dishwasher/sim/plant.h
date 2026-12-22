// plant.h - a pretend dishwasher: water, heat and drying. No hardware needed.
//
// It is a lumped model: good for "what happens to the cycle if..." and for rough
// temperatures and times. It does not prove the dishes come out clean.
// Every number marked GUESS should be replaced once you have measured the real thing.
#pragma once
#include <math.h>
#include "../firmware/dishwasher/cycle.h"

struct Group { const char* name; float area, heat, exposure, film, temp; };   // m2, J/K, 0-1, grams, C

struct Plant {
  // ---- things you can change ----
  float room_c = 21, room_rh = 0.5f, tap_c = 49;    // room and the water you pour in
  float fill_l = 5, jug_l = 5;                      // litres in the tub, litres in the rinse jug
  float wash_lpm = 37.5f, drain_lpm = 7, jug_lpm = 7.5f;
  float air_m3s = 0.024f, air_ms = 0.35f;           // one PC fan: about 50 CFM once ducted, 0.35 m/s past the dishes (GUESS)
  float heater_w = 0;                               // "what if" only: heat added to the drying air
  float film_gm2 = 50;                              // GUESS water left clinging after draining, g/m2
  // ---- faults you can switch on ----
  bool drain_blocked = false, probe_dead = false, float_stuck_up = false, float_stuck_down = false;
  bool wash_dead = false, fan_dead = false, master_welded = false;
  float leak_lpm = 0;

  // ---- state ----
  bool  lid_closed = true, button = false;
  float sump_l = 0, held_l = 0, water_c = 21, jug_c = 49, struct_c = 21, soil_g = 25, dissolved_g = 0, carry_gl = 0;
  float leaked_l = 0, drained_l = 0, dry_energy_j = 0;
  Group g[5] = {{"plates",  .470f, 1170, 1.0f, 0, 21}, {"bowls", .370f, 860, 0.8f, 0, 21},   // exposure = GUESS
                {"cups",    .272f,  220, 0.6f, 0, 21}, {"cutlery", .130f, 600, 1.0f, 0, 21},
                {"rack+tub", 1.2f, 7600, 0.7f, 0, 21}};
  static const int N = 5;

  void pour() {                                      // loses 1 C on the way, then runs over the cold rack and tub floor
    const float TOUCHED = 3000;                      // GUESS: J/K of cold things the water meets before START
    float all = 0, m = fill_l * 4186; for (auto& q : g) all += q.heat;
    float t = (m * (tap_c - 1) + TOUCHED * struct_c) / (m + TOUCHED);
    for (auto& q : g) q.temp += TOUCHED / all * (t - q.temp);
    if (sump_l > 0.05f) t = (t * fill_l + water_c * sump_l) / (fill_l + sump_l);
    sump_l += fill_l; water_c = t; struct_c = g[4].temp; jug_c = tap_c - 1;
  }

  // Litres in the tilted tub -> depth in mm at the pump corner (fit to the exact wedge shape, design/checks.py).
  float depth_mm() const { return sump_l <= 0 ? 0 : 30.2f * powf(sump_l, 0.365f); }
  bool  float_up() const {
    if (float_stuck_up) return true;
    if (float_stuck_down) return false;
    return depth_mm() > 35;                          // set the float to drop at 35 mm (1.5 L), before the wash pump sucks air
  }
  float dish_film() const { float s = 0; for (int i = 0; i < 4; i++) s += g[i].film; return s; }

  Inputs sense() const {
    Inputs in;
    in.button = button;
    in.lid_closed = lid_closed;
    in.float_up = float_up();
    in.temp_c = probe_dead ? -127 : sump_l > 0.05f ? water_c : struct_c;
    return in;
  }

  static float w_sat(float t) {                      // kg water per kg dry air, saturated
    float p = 610.8f * expf(17.27f * t / (t + 237.3f));
    return 0.622f * p / (101325 - p);
  }

  void step(Outputs o, float dt) {
    if (!lid_closed && !master_welded) o = Outputs();   // the lid switches really cut motor power
    bool spray = o.wash && !wash_dead && depth_mm() > 30;   // below this the pump, 15 mm uphill of the corner, sucks air
    const float CW = 4186;

    // --- water moving about ---
    float want = spray ? 1.4f : 0;                   // litres in pipes, in the air and on surfaces while spraying (GUESS)
    float move = (want - held_l) * (1 - expf(-dt / (spray ? 2.f : 8.f)));
    if (move > sump_l) move = sump_l;
    held_l += move; sump_l -= move;
    if (o.drain && !drain_blocked && depth_mm() > 12) { float d = fminf(sump_l, drain_lpm / 60 * dt); take(d); drained_l += d; }
    if (o.rinse && jug_l > 0) {
      float d = fminf(jug_l, jug_lpm / 60 * dt), have = sump_l + held_l;
      if (have > 0) carry_gl = dissolved_g / have;
      water_c = (water_c * (have + 1e-4f) + jug_c * d) / (have + d + 1e-4f);
      jug_l -= d; sump_l += d;
    }
    if (leak_lpm > 0 && sump_l > 0) { float d = fminf(sump_l, leak_lpm / 60 * dt); take(d); leaked_l += d; }

    // --- heat and washing while spraying ---
    if (spray) {
      float mc = (sump_l + held_l) * CW, q = 0;
      for (int i = 0; i < N; i++) {
        float x = (water_c - g[i].temp) * g[i].heat * (1 - expf(-dt / (i == 4 ? 40.f : 10.f)));
        g[i].temp += x / g[i].heat; q += x;
        g[i].film = g[i].area * film_gm2;
      }
      q += (7.0f * (water_c - room_c) + 30) * dt;    // walls 7 W/K, steam past the lid 30 W
      water_c -= q / mc;
      float k = 0.018f * powf(2, (water_c - 40) / 10); // GUESS: half the fresh soil gone every 40 s at 40 C
      float off = soil_g * (1 - expf(-k * dt)); soil_g -= off; dissolved_g += off;
    } else if (sump_l > 0.05f) water_c -= 5.0f * (water_c - room_c) * dt / (sump_l * CW + 2000);
    struct_c = g[4].temp;

    // --- drying ---
    bool fan = o.fan && !fan_dead;
    float md = 1.2f * (fan ? air_m3s : 0.002f), v = fan ? air_ms : 0.05f;
    float wr = room_rh * w_sat(room_c), wa = wr, ta = room_c + (fan ? heater_w / (md * 1006) : 0);
    float k[N], h[N];
    for (int i = 0; i < N; i++) {
      float fine = 20 * g[i].area;                   // below 20 g/m2 the film breaks into shrinking drops
      float wet = g[i].film <= 0 ? 0 : fminf(1, powf(g[i].film / fine, 0.67f));
      k[i] = (25 + 19 * v) / 3600 * g[i].area * g[i].exposure * wet;                 // kg/s per unit humidity
      h[i] = (25 + 19 * v) / 3600 * 1006 * g[i].area * g[i].exposure;                // W/K
    }
    float a = md, b = md * wr, c = md * 1006, d = md * 1006 * ta;                     // well-mixed air in the tub
    for (int i = 0; i < N; i++) { a += k[i]; b += k[i] * w_sat(g[i].temp); c += h[i]; d += h[i] * g[i].temp; }
    wa = b / a; ta = d / c;
    if (!spray) for (int i = 0; i < N; i++) {
      float e = fmaxf(0, k[i] * (w_sat(g[i].temp) - wa)) * 1000 * dt;                 // grams
      if (e > g[i].film) e = g[i].film;
      g[i].film -= e;
      g[i].temp += (h[i] * (ta - g[i].temp) * dt - e * 2430) / g[i].heat;
    }
  }

 private:
  void take(float d) { float have = sump_l + held_l; if (have > 0) dissolved_g *= 1 - d / have; sump_l -= d; }
};
