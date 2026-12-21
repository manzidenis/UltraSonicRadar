
const int trigPin = 9;
const int echoPin = 10;

void setup() {
  Serial.begin(9600);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  digitalWrite(trigPin, LOW);

  Serial.println("duration_us,distance_cm");
}

void loop() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);

  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  unsigned long duration =
      pulseIn(echoPin, HIGH, 30000UL);

  if (duration == 0) {
    Serial.println("0,");
  } else {
    // Assumes speed of sound = 343 m/s
    float distance = duration * 0.0343 / 2.0;
    float calibratedDistance = 1.018738 * distance + 0.229706;

    Serial.print(duration);
    Serial.print(",");
    Serial.println(distance, 3);
  }

  delay(100);
}
