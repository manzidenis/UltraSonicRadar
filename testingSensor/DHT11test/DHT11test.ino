
#include <DHT.h>
#include <math.h>

#define TRIG_PIN 9
#define ECHO_PIN 10
#define DHT_PIN 2
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);

float temperatureC = NAN;

void setup() {
  Serial.begin(9600);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);

  dht.begin();

  Serial.println(
    "duration_us,temperature_c,raw_cm,temp_corrected_cm"
  );
}

void loop() {
  // DHT11 should not be read too frequently
  static unsigned long lastTempRead = 0;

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

  // Trigger ultrasonic sensor
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  unsigned long duration =
    pulseIn(ECHO_PIN, HIGH, 30000UL);

  // Fixed speed: 343 m/s
  float rawDistance = NAN;
  float correctedDistance = NAN;

  if (duration > 0) {
    rawDistance = duration * 0.0343 / 2.0;

    if (!isnan(temperatureC)) {
      // Speed of sound in m/s
      float speed = 331.3 + 0.606 * temperatureC;

      // Convert speed to cm/us
      correctedDistance =
        duration * (speed / 10000.0) / 2.0;
    }
  }

  Serial.print(duration);
  Serial.print(",");

  if (!isnan(temperatureC))
    Serial.print(temperatureC, 2);
  Serial.print(",");

  if (!isnan(rawDistance))
    Serial.print(rawDistance, 3);
  Serial.print(",");

  if (!isnan(correctedDistance))
    Serial.print(correctedDistance, 3);

  Serial.println();

  delay(100);
}
