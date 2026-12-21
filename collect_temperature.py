
import csv
import time
import serial
from pathlib import Path

# Arduino settings
PORT = "COM5"  # Change to your Arduino COM port
BAUD_RATE = 9600

# Experiment settings
NUM_SAMPLES = 30
DISTANCES = [27.94, 55.88, 83.82]  # US Letter paper
FILE = Path("temperature_experiment.csv")

with serial.Serial(PORT, BAUD_RATE, timeout=2) as arduino:
    time.sleep(2)
    arduino.reset_input_buffer()

    with FILE.open("w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow([
            "actual_cm",
            "duration_us",
            "temperature_c",
            "raw_cm",
            "temp_corrected_cm"
        ])

        for actual in DISTANCES:
            input(
                f"\nPlace obstacle at {actual} cm "
                "and press ENTER to start..."
            )

            arduino.reset_input_buffer()
            collected = 0

            while collected < NUM_SAMPLES:
                line = arduino.readline().decode(
                    "utf-8", errors="ignore"
                ).strip()

                parts = line.split(",")

                if len(parts) != 4:
                    continue

                try:
                    duration = int(parts[0])
                    temperature = float(parts[1])
                    raw = float(parts[2])
                    corrected = float(parts[3])

                    if duration <= 0:
                        continue

                except ValueError:
                    continue

                writer.writerow([
                    actual,
                    duration,
                    temperature,
                    raw,
                    corrected
                ])

                f.flush()
                collected += 1

                print(
                    f"{collected}/30 | "
                    f"T={temperature:.1f} C | "
                    f"Raw={raw:.2f} cm | "
                    f"Corrected={corrected:.2f} cm"
                )

print(f"\nDone! Saved results to {FILE}")
