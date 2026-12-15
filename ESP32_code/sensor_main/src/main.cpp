/* pH Sensor */
/*
// DFRobot Gravity Analog pH Meter V2 + ESP32 DevKit
// Wiring: sensor V -> 3V3, G -> GND, A -> GPIO35
#include <Arduino.h>
#define PH_PIN 35
#define SAMPLES 30

// Two-point calibration (millivolts read in each buffer solution).
// Replace with your own readings after calibrating.
float neutralMV = 1500.0;   // reading in pH 7.00 buffer
float acidMV    = 2032.44;  // reading in pH 4.00 buffer

float readMillivolts() {
  uint32_t sum = 0;
  for (int i = 0; i < SAMPLES; i++) {
    sum += analogReadMilliVolts(PH_PIN);
    delay(10);
  }
  return sum / (float)SAMPLES;
}

float mvToPH(float mv) {
  float slope = (7.0 - 4.0) / ((neutralMV - 1500.0) / 3.0 - (acidMV - 1500.0) / 3.0);
  float intercept = 7.0 - slope * (neutralMV - 1500.0) / 3.0;
  return slope * (mv - 1500.0) / 3.0 + intercept;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(PH_PIN, ADC_11db);  // ~0-3.1 V range
}

void loop() {
  float mv = readMillivolts();
  Serial.printf("Voltage: %.1f mV  |  pH: %.2f\n", mv, mvToPH(mv));
  delay(1000);
}

*/

/* TDS sensor */
/*
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define TDS_PIN  32
#define SAMPLES  30

Adafruit_SSD1306 display(128, 64, &Wire, -1);

float temperatureC = 25.0;   // set manually, or feed in a DS18B20 reading
float kFactor = 1.0;         // calibration multiplier

float readMillivolts() {
  uint32_t sum = 0;
  for (int i = 0; i < SAMPLES; i++) {
    sum += analogReadMilliVolts(TDS_PIN);
    delay(10);
  }
  return sum / (float)SAMPLES;
}

float mvToTDS(float mv) {
  float v = mv / 1000.0;
  float vc = v / (1.0 + 0.02 * (temperatureC - 25.0));
  float tds = (133.42 * vc * vc * vc - 255.86 * vc * vc + 857.39 * vc) * 0.5;
  return tds * kFactor;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(TDS_PIN, ADC_11db);

  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  float mv = readMillivolts();
  float tds = mvToTDS(mv);

  Serial.printf("TDS: %.0f ppm (%.0f mV)\n", tds, mv);

  display.clearDisplay();

  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("TDS");
  display.setCursor(80, 0);
  display.printf("%.0f mV", mv);

  display.setTextSize(3);
  display.setCursor(0, 20);
  display.printf("%.0f", tds);

  display.setTextSize(2);
  display.setCursor(0, 48);
  display.print("ppm");

  display.display();
  delay(1000);
}
*/

/* Turbidity sensor 
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define TURB_PIN 34
#define SAMPLES  30

Adafruit_SSD1306 display(128, 64, &Wire, -1);

// Reading in clean, clear water. Replace with your own after the baseline step below.
float clearMV = 2800.0;

float readMillivolts() {
  uint32_t sum = 0;
  for (int i = 0; i < SAMPLES; i++) {
    sum += analogReadMilliVolts(TURB_PIN);
    delay(10);
  }
  return sum / (float)SAMPLES;
}

// 0% = as clear as your reference water, 100% = fully blocked light
float mvToTurbidityPct(float mv) {
  float pct = (1.0 - mv / clearMV) * 100.0;
  if (pct < 0) pct = 0;
  if (pct > 100) pct = 100;
  return pct;
}

const char* label(float pct) {
  if (pct < 5)  return "Clear";
  if (pct < 20) return "Slightly cloudy";
  if (pct < 50) return "Cloudy";
  return "Very dirty";
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(TURB_PIN, ADC_11db);

  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  float mv = readMillivolts();
  float pct = mvToTurbidityPct(mv);

  Serial.printf("Voltage: %.0f mV | Turbidity: %.1f %% | %s\n", mv, pct, label(pct));

  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Turbidity");
  display.setCursor(80, 0);
  display.printf("%.0f mV", mv);

  display.setTextSize(3);
  display.setCursor(0, 18);
  display.printf("%.0f%%", pct);

  display.setTextSize(1);
  display.setCursor(0, 52);
  display.print(label(pct));
  display.display();

  delay(1000);
}*/

#include <Arduino.h>
#include <ESP32Servo.h>

#define ESC1_PIN 18
#define ESC2_PIN 19

// From the U2 Mini manual: 1.0 ms = full reverse, 1.5 ms = stop, 2.0 ms = full forward, 50 Hz
const int MIN_US     = 1000;
const int NEUTRAL_US = 1500;
const int MAX_US     = 2000;

const int MAX_PCT = 40;   // safety limit, raise once tested

// Set to -1 if a thruster pushes the wrong way
const int DIR1 = 1;
const int DIR2 = 1;

Servo esc1, esc2;

// +/-100% = 1000..2000 us (5 us per percent)
int pctToUs(int pct) {
  pct = constrain(pct, -MAX_PCT, MAX_PCT);
  return NEUTRAL_US + pct * 5;
}

void setPct(Servo &esc, int pct) {
  esc.writeMicroseconds(pctToUs(pct));
}

void stopAll() {
  esc1.writeMicroseconds(NEUTRAL_US);
  esc2.writeMicroseconds(NEUTRAL_US);
}

void setup() {
  Serial.begin(115200);
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);

  esc1.setPeriodHertz(50);
  esc2.setPeriodHertz(50);
  esc1.attach(ESC1_PIN, MIN_US, MAX_US);
  esc2.attach(ESC2_PIN, MIN_US, MAX_US);

  stopAll();   // hold 1.5 ms so the ESC sees a valid stop signal
  Serial.println("Holding neutral (1500 us) for 5 s, keep thrusters clear...");
  delay(5000);

  Serial.println("Ready. Commands:");
  Serial.println("  <n>        both thrusters, -40..40 (%)");
  Serial.println("  1 <n>      thruster 1 only (%)");
  Serial.println("  2 <n>      thruster 2 only (%)");
  Serial.println("  u1 <us>    thruster 1 raw pulse, 1000..2000 (e.g. u1 1560)");
  Serial.println("  u2 <us>    thruster 2 raw pulse");
  Serial.println("  0          stop both");
}

void loop() {
  if (!Serial.available()) return;

  String s = Serial.readStringUntil('\n');
  s.trim();
  if (!s.length()) return;

  if (s.startsWith("u1 ")) {
    int us = constrain(s.substring(3).toInt(), 1000 + (50 - MAX_PCT) * 5 * 0 + 1500 - MAX_PCT * 5 - 1500 + 1000, 2000);
    us = constrain(us, NEUTRAL_US - MAX_PCT * 5, NEUTRAL_US + MAX_PCT * 5);
    esc1.writeMicroseconds(us);
    Serial.printf("T1: %d us\n", us);
  } else if (s.startsWith("u2 ")) {
    int us = constrain(s.substring(3).toInt(), NEUTRAL_US - MAX_PCT * 5, NEUTRAL_US + MAX_PCT * 5);
    esc2.writeMicroseconds(us);
    Serial.printf("T2: %d us\n", us);
  } else if (s.startsWith("1 ")) {
    int p = s.substring(2).toInt();
    setPct(esc1, p * DIR1);
    Serial.printf("T1: %d%% (%d us)\n", p, pctToUs(p * DIR1));
  } else if (s.startsWith("2 ")) {
    int p = s.substring(2).toInt();
    setPct(esc2, p * DIR2);
    Serial.printf("T2: %d%% (%d us)\n", p, pctToUs(p * DIR2));
  } else {
    int p = s.toInt();
    setPct(esc1, p * DIR1);
    setPct(esc2, p * DIR2);
    Serial.printf("Both: %d%% (%d us)\n", p, pctToUs(p));
  }
}
