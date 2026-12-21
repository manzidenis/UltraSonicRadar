
#include <Servo.h>
#include <DHT.h>
#include <math.h>

#define TRIG_PIN 9
#define ECHO_PIN 10
#define SERVO_PIN 3
#define DHT_PIN 2
#define DHT_TYPE DHT11

Servo radarServo;
DHT dht(DHT_PIN, DHT_TYPE);

float temperatureC = NAN;

const int MIN_ANGLE = 20;
const int MAX_ANGLE = 160;
const int STEP_ANGLE = 5;

const int SETTLE_MS = 200;

unsigned long lastTempRead = 0;

void updateTemperature() {
  if (lastTempRead == 0 ||
      millis() - lastTempRead >= 2000) {

    float t = dht.readTemperature();

    if (!isnan(t)) {
      temperatureC = t;
    } else {
      temperatureC = NAN;
    }

    lastTempRead = millis();
  }
}

unsigned long measureEcho() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  return pulseIn(ECHO_PIN, HIGH, 30000UL);
}

void scanAt(int angle) {
  radarServo.write(angle);

  // Let motor reach the requested angle
  delay(SETTLE_MS);

  updateTemperature();

  unsigned long duration = measureEcho();

  float rawCm = NAN;
  float tempCm = NAN;

  if (duration > 0) {
    rawCm = duration * 0.0343 / 2.0;

    if (!isnan(temperatureC)) {
      float speed = 331.3 + 0.606 * temperatureC;
      tempCm = duration * (speed / 10000.0) / 2.0;
    }
  }

  // CSV output
  Serial.print(angle);
  Serial.print(",");
  Serial.print(duration);
  Serial.print(",");

  if (!isnan(temperatureC)) {
    Serial.print(temperatureC, 2);
  }
  Serial.print(",");

  if (!isnan(rawCm)) {
    Serial.print(rawCm, 3);
  }
  Serial.print(",");

  if (!isnan(tempCm)) {
    Serial.print(tempCm, 3);
  }

  Serial.println();
}

void setup() {
  Serial.begin(9600);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);

  dht.begin();

  radarServo.write(90);
  radarServo.attach(SERVO_PIN);
  delay(1000);

  Serial.println(
    "angle_deg,duration_us,temperature_c,raw_cm,temp_corrected_cm"
  );
}

void loop() {
  // Left to right
  for (int angle = MIN_ANGLE;
       angle <= MAX_ANGLE;
       angle += STEP_ANGLE) {
    scanAt(angle);
  }

  // Right to left, without repeating endpoints
  for (int angle = MAX_ANGLE - STEP_ANGLE;
       angle > MIN_ANGLE;
       angle -= STEP_ANGLE) {
    scanAt(angle);
  }
}
