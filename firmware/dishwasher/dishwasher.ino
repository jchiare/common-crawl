// Countertop dishwasher - Arduino Nano. No libraries needed.
// All the logic is in cycle.h. This file only connects it to pins.
#include "cycle.h"

const uint8_t PIN_BUTTON = 2;   // button to GND
const uint8_t PIN_FLOAT  = 3;   // float switch to GND, closed when the float is up
const uint8_t PIN_WASH   = 4;   // relay IN1
const uint8_t PIN_DRAIN  = 5;   // relay IN2
const uint8_t PIN_FILL   = 6;   // relay IN3
const uint8_t PIN_FAN    = 7;   // relay IN4
const uint8_t PIN_BEEP   = 8;   // active buzzer +
const uint8_t PIN_LED    = LED_BUILTIN;

// Cheap relay boards switch ON when the pin is LOW. Set false for the other kind.
const bool RELAY_ON_IS_LOW = true;

// Bench test without waiting: open Serial Monitor at 115200 and type a letter:
// w d f a = run wash, drain, fill, fan (air) for 5 s each. Pumps must not run dry: unplug them or add water.
Cycle cycle;
State lastState = FAULT;

void relay(uint8_t pin, bool on) { digitalWrite(pin, (on != RELAY_ON_IS_LOW) ? HIGH : LOW); }

void setup() {
  const uint8_t relays[] = { PIN_WASH, PIN_DRAIN, PIN_FILL, PIN_FAN };
  for (uint8_t p : relays) { relay(p, false); pinMode(p, OUTPUT); }   // off before output: no blip
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_FLOAT, INPUT_PULLUP);
  pinMode(PIN_BEEP, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  Serial.begin(115200);
}

void benchTest() {
  uint8_t pin;
  switch (Serial.read()) {
    case 'w': pin = PIN_WASH;  break;
    case 'd': pin = PIN_DRAIN; break;
    case 'f': pin = PIN_FILL;  break;
    case 'a': pin = PIN_FAN;   break;
    default: return;
  }
  relay(pin, true); delay(5000); relay(pin, false);
}

void loop() {
  uint32_t now = millis();
  if (cycle.state == IDLE) benchTest();

  Inputs in;
  in.button = digitalRead(PIN_BUTTON) == LOW;
  in.water  = digitalRead(PIN_FLOAT) == LOW;
  Outputs o = cycle.step(in, now);

  relay(PIN_WASH, o.wash);
  relay(PIN_DRAIN, o.drain);
  relay(PIN_FILL, o.fill);
  relay(PIN_FAN, o.fan);
  digitalWrite(PIN_BEEP, o.beep);
  digitalWrite(PIN_LED, o.led);

  if (cycle.state != lastState) {                       // log for your beta notes
    static const char* const names[] = {"IDLE","WASH","CHECK","DRAIN1","FILL","RINSE","DRAIN2","DRY","DONE","FAULT"};
    Serial.print(now / 1000); Serial.print(" s  "); Serial.print(names[cycle.state]);
    if (cycle.state == FAULT) { Serial.print(" #"); Serial.print(cycle.fault); }
    Serial.println();
    lastState = cycle.state;
  }
  delay(20);
}
