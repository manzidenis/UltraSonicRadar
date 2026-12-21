
#include <Servo.h>

Servo radarServo;

const int SERVO_PIN = 3;

void setup() {
  Serial.begin(9600);

  radarServo.attach(SERVO_PIN);

  // Start at the center
  radarServo.write(90);
  delay(1000);
}

void loop() {

  // Rotate from 20 to 160 degrees
  for (int angle = 20; angle <= 160; angle += 5) {
    radarServo.write(angle);

    Serial.print("Angle: ");
    Serial.println(angle);

    delay(150);
  }

  delay(500);

  // Rotate backward
  for (int angle = 160; angle >= 20; angle -= 5) {
    radarServo.write(angle);

    Serial.print("Angle: ");
    Serial.println(angle);

    delay(150);
  }

  delay(500);
}
