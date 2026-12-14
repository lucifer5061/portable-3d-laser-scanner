/*
 * Portable 3D Laser Scanner — Arduino Uno firmware
 * ------------------------------------------------
 * Drives a 36-36ZY-1280 geared DC motor through a BTS7960 H-bridge, reads a
 * quadrature encoder and four Hall-effect reference sensors, and streams the
 * stage angle over USB serial at 9600 baud.
 *
 * Serial protocol
 *   Host -> Arduino : "<pwm>\n"       (0-255; 0 stops the sweep)
 *   Arduino -> host : "Angle: 45.20 | H1: NO | H2: NO | RPM: 17.3"
 *
 * Reconstructed and cleaned for release from the FYDP thesis appendix.
 * Pin assignments match docs/wiring.md — verify them for your own build.
 */

#include <Arduino.h>

// ------------------------------ pins ---------------------------------------
const uint8_t PIN_RPWM = 5;
const uint8_t PIN_LPWM = 6;
const uint8_t PIN_R_EN = 7;
const uint8_t PIN_L_EN = 8;

const uint8_t PIN_ENC_A = 2;   // interrupt 0
const uint8_t PIN_ENC_B = 3;   // interrupt 1

const uint8_t PIN_H1 = 9;
const uint8_t PIN_H2 = 10;
const uint8_t PIN_H3 = 11;
const uint8_t PIN_H4 = 12;

// --------------------------- motor constants -------------------------------
const float PPR = 12.0;              // encoder pulses per motor revolution
const float GEAR_RATIO = 369.0;      // planetary reduction
const float COUNTS_PER_OUT_REV = PPR * GEAR_RATIO;   // ~4428

const float SWEEP_LIMIT_DEG = 90.0;  // mechanical sweep limit
const unsigned long REPORT_MS = 100;

// ------------------------------ state --------------------------------------
volatile long encoderCount = 0;
int sweepDirection = 1;             // +1 = forward, -1 = reverse
int driveSpeed = 0;                 // 0-255 PWM
float angleDeg = 0.0;
float rpm = 0.0;

unsigned long lastReport = 0;
unsigned long lastRpmSample = 0;
long lastRpmCount = 0;

// --------------------------- encoder ISR -----------------------------------
void encoderISR() {
  // Single-edge counting on A; direction from B.
  if (digitalRead(PIN_ENC_B) == HIGH) {
    encoderCount++;
  } else {
    encoderCount--;
  }
}

// ----------------------------- helpers -------------------------------------
void stopMotor() {
  analogWrite(PIN_RPWM, 0);
  analogWrite(PIN_LPWM, 0);
}

void driveMotor(int speed, int direction) {
  speed = constrain(speed, 0, 255);
  if (speed == 0) {
    stopMotor();
    return;
  }
  if (direction >= 0) {
    analogWrite(PIN_LPWM, 0);
    analogWrite(PIN_RPWM, speed);
  } else {
    analogWrite(PIN_RPWM, 0);
    analogWrite(PIN_LPWM, speed);
  }
}

bool hallActive(uint8_t pin) {
  // Most Hall modules are active-low; invert if yours are active-high.
  return digitalRead(pin) == LOW;
}

// ------------------------------ setup --------------------------------------
void setup() {
  pinMode(PIN_RPWM, OUTPUT);
  pinMode(PIN_LPWM, OUTPUT);
  pinMode(PIN_R_EN, OUTPUT);
  pinMode(PIN_L_EN, OUTPUT);

  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), encoderISR, RISING);

  pinMode(PIN_H1, INPUT_PULLUP);
  pinMode(PIN_H2, INPUT_PULLUP);
  pinMode(PIN_H3, INPUT_PULLUP);
  pinMode(PIN_H4, INPUT_PULLUP);

  digitalWrite(PIN_R_EN, HIGH);
  digitalWrite(PIN_L_EN, HIGH);
  stopMotor();

  Serial.begin(9600);
  Serial.println("Portable 3D scanner motor controller ready.");
}

// ------------------------------- loop --------------------------------------
void loop() {
  // ---- serial command -----------------------------------------------------
  if (Serial.available() > 0) {
    int value = Serial.parseInt();
    // Drain the newline so parseInt does not stall on the next call.
    while (Serial.available() > 0 && Serial.peek() != '\n') {
      Serial.read();
    }
    if (value >= 0 && value <= 255) {
      driveSpeed = value;
      if (driveSpeed == 0) {
        stopMotor();
      }
    }
  }

  // ---- angle from encoder -------------------------------------------------
  noInterrupts();
  long counts = encoderCount;
  interrupts();
  angleDeg = (counts / COUNTS_PER_OUT_REV) * 360.0;

  // ---- sweep limits -------------------------------------------------------
  bool atH1 = hallActive(PIN_H1);
  bool atH2 = hallActive(PIN_H2);

  if (angleDeg >= SWEEP_LIMIT_DEG || atH2) {
    sweepDirection = -1;
  } else if (angleDeg <= -SWEEP_LIMIT_DEG || atH1) {
    sweepDirection = 1;
  }

  if (driveSpeed > 0) {
    driveMotor(driveSpeed, sweepDirection);
  } else {
    stopMotor();
  }

  // ---- RPM estimate (output shaft) ---------------------------------------
  unsigned long now = millis();
  if (now - lastRpmSample >= 200) {
    long delta = counts - lastRpmCount;
    float dt = (now - lastRpmSample) / 1000.0;
    rpm = (delta / COUNTS_PER_OUT_REV) / dt * 60.0;
    lastRpmCount = counts;
    lastRpmSample = now;
  }

  // ---- telemetry ----------------------------------------------------------
  if (now - lastReport >= REPORT_MS) {
    lastReport = now;
    Serial.print("Angle: ");
    Serial.print(angleDeg, 2);
    Serial.print(" | H1: ");
    Serial.print(atH1 ? "YES" : "NO");
    Serial.print(" | H2: ");
    Serial.print(atH2 ? "YES" : "NO");
    Serial.print(" | RPM: ");
    Serial.println(rpm, 1);
  }
}
