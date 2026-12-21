
import serial
import csv
import time
from pathlib import Path

# CHANGE THIS to your Arduino port
PORT = "COM5"
BAUD_RATE = 9600

# US letter length = 27.94 cm
ACTUAL_DISTANCE = 27.94
NUM_SAMPLES = 30

FILE = Path("radar_measurements2.csv")

with serial.Serial(PORT, BAUD_RATE, timeout=2) as arduino:
    time.sleep(2)  # Arduino may reset on connection
    arduino.reset_input_buffer()

    write_header = not FILE.exists() or FILE.stat().st_size == 0

    with open(FILE, "a", newline="") as f:
        writer = csv.writer(f)

        if write_header:
            writer.writerow([
                "actual_cm",
                "duration_us",
                "distance_cm"
            ])

        collected = 0

        while collected < NUM_SAMPLES:
            line = arduino.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            parts = line.split(",")

            if len(parts) != 2:
                continue

            try:
                duration = int(parts[0])
                measured = float(parts[1])

                if duration <= 0:
                    continue

            except ValueError:
                continue

            writer.writerow([
                ACTUAL_DISTANCE,
                duration,
                measured
            ])

            collected += 1

            print(
                f"{collected}/{NUM_SAMPLES}: "
                f"{measured:.2f} cm"
            )

print(f"\nSaved {NUM_SAMPLES} readings to {FILE}")
