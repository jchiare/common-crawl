// dishwasher.ino - connects the state machine in cycle.h to real pins.
// Board: Arduino Uno R3 (or clone).
// Libraries (Arduino IDE > Library Manager): OneWire, DallasTemperature.
#include <OneWire.h>
#include <DallasTemperature.h>
#include <avr/wdt.h>
#include "cycle.h"

// ---- pins (match docs/BUILD.md wiring table) ----
const uint8_t PIN_BUTTON = 2;   // to GND when pressed
const uint8_t PIN_FLOAT  = 3;   // to GND when water lifts the float
const uint8_t PIN_TEMP   = 4;   // DS18B20 data
const uint8_t PIN_WASH   = 5;   // relay IN1
const uint8_t PIN_DRAIN  = 6;   // relay IN2
const uint8_t PIN_RINSE  = 7;   // relay IN3
const uint8_t PIN_FAN    = 8;   // relay IN4
const uint8_t PIN_LIGHT  = 9;   // 5 V ring light in the button
const uint8_t PIN_BEEP   = 10;  // active buzzer
const uint8_t PIN_LID    = A0;  // 0-25 V sensor on the wire from the lid switches to the master relay coil

const uint8_t RELAY_ON = HIGH, RELAY_OFF = LOW;   // relay board jumpers on H. Off while the Uno starts up or resets
const int     LID_ADC_MIN = 327;                  // 8 V at the sensor input (12 V reads ~491)

Cycle cycle;
OneWire wire(PIN_TEMP);
DallasTemperature probe(&wire);
float   temp_c = -127;
uint8_t lid_low_count = 255;                      // starts as "open" until proven closed

void relay(uint8_t pin, bool on) { digitalWrite(pin, on ? RELAY_ON : RELAY_OFF); }

void setup() {
  const uint8_t relays[] = {PIN_WASH, PIN_DRAIN, PIN_RINSE, PIN_FAN};
  for (uint8_t p : relays) { digitalWrite(p, RELAY_OFF); pinMode(p, OUTPUT); }  // OFF before OUTPUT
  pinMode(PIN_LIGHT, OUTPUT);
  pinMode(PIN_BEEP, OUTPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_FLOAT, INPUT_PULLUP);
  Serial.begin(9600);
  Serial.println(F("seconds,state,in_state_s,temp_c,float_up,lid_closed,fault"));
  probe.begin();
  probe.setWaitForConversion(false);              // never block the loop
  probe.requestTemperatures();
  wdt_enable(WDTO_2S);                            // reboot (= everything off) if the code hangs
}

void loop() {
  static uint32_t last = millis(), last_second = 0;
  uint32_t now = millis(), dt = now - last;
  if (dt < 50) return;                            // 20 ticks per second
  last = now;
  wdt_reset();

  // Three low readings in a row = lid open, so a motor starting does not look like the lid.
  if (analogRead(PIN_LID) >= LID_ADC_MIN) lid_low_count = 0;
  else if (lid_low_count < 255) lid_low_count++;

  Inputs in;
  in.button     = digitalRead(PIN_BUTTON) == LOW;
  in.float_up   = digitalRead(PIN_FLOAT) == LOW;
  in.lid_closed = lid_low_count < 3;
  in.temp_c     = temp_c;

  Outputs out = cycle.tick(in, dt);
  relay(PIN_WASH, out.wash);
  relay(PIN_DRAIN, out.drain);
  relay(PIN_RINSE, out.rinse);
  relay(PIN_FAN, out.fan);
  digitalWrite(PIN_LIGHT, out.light);
  digitalWrite(PIN_BEEP, out.beep);

  if (now - last_second >= 1000) {                // once a second: temperature + log line
    last_second = now;
    temp_c = probe.getTempCByIndex(0);            // result of the request made a second ago
    probe.requestTemperatures();
    Serial.print(now / 1000);            Serial.print(',');
    Serial.print(state_name(cycle.state)); Serial.print(',');
    Serial.print(cycle.in_state_ms / 1000); Serial.print(',');
    Serial.print(temp_c, 1);             Serial.print(',');
    Serial.print(in.float_up);           Serial.print(',');
    Serial.print(in.lid_closed);         Serial.print(',');
    Serial.println(cycle.fault);
  }
}
