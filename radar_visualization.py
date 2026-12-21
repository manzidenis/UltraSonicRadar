
import csv
import math
import time
from pathlib import Path
from statistics import median

import numpy as np
import serial
import matplotlib.pyplot as plt

# ===== SETTINGS =====
PORT = "COM5"
BAUD = 9600

STOP_DISTANCE = 30.0
MAX_DISTANCE = 300.0
MIN_COVERAGE = 0.80

MIN_ANGLE = 20
MAX_ANGLE = 160
STEP = 5

# ===== FINAL EXPERIMENT =====
# Change this name for each scenario.
SCENARIO = "S1_forward_clear"

# Creates separate CSV files for each scenario.
POINTS_FILE = Path(f"{SCENARIO}_points.csv")
SUMMARY_FILE = Path(f"{SCENARIO}_summary.csv")

# Physical left/right may need swapping
# depending on how the servo is mounted.
SECTORS = {
    "LEFT": list(range(20, 70, 5)),
    "FORWARD": list(range(70, 115, 5)),
    "RIGHT": list(range(115, 165, 5)),
}

ALL_ANGLES = list(range(20, 161, 5))


def spatial_median_filter(scan):
    """Median of neighboring angles for visualization."""
    result = {}

    for angle in ALL_ANGLES:
        neighbors = [
            scan.get(a)
            for a in (angle - 5, angle, angle + 5)
            if a in scan and scan.get(a) is not None
        ]

        if scan.get(angle) is not None:
            result[angle] = median(neighbors)
        else:
            result[angle] = None

    return result


def sector_status(scan, angles):
    """Classify a sector as CLEAR, BLOCKED or UNKNOWN."""

    valid = [
        scan[a] for a in angles
        if scan.get(a) is not None
    ]

    coverage = len(valid) / len(angles)

    if valid and min(valid) < STOP_DISTANCE:
        return "BLOCKED", coverage, min(valid)

    if coverage < MIN_COVERAGE:
        return "UNKNOWN", coverage, None

    return "CLEAR", coverage, min(valid)


def choose_direction(scan):
    results = {
        name: sector_status(scan, angles)
        for name, angles in SECTORS.items()
    }

    left = results["LEFT"][0]
    forward = results["FORWARD"][0]
    right = results["RIGHT"][0]

    if forward == "CLEAR":
        decision = "GO FORWARD"

    elif forward == "UNKNOWN":
        decision = "UNKNOWN - STOP"

    elif left == "CLEAR" and right == "CLEAR":
        left_space = results["LEFT"][2]
        right_space = results["RIGHT"][2]

        decision = (
            "TURN LEFT"
            if left_space >= right_space
            else "TURN RIGHT"
        )

    elif left == "CLEAR":
        decision = "TURN LEFT"

    elif right == "CLEAR":
        decision = "TURN RIGHT"

    elif left == "BLOCKED" and right == "BLOCKED":
        decision = "STOP - BLOCKED"

    else:
        decision = "UNKNOWN - STOP"

    return decision, results


# ===== RADAR DISPLAY =====
plt.ion()

fig, ax = plt.subplots(
    subplot_kw={"projection": "polar"},
    figsize=(9, 7)
)

ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.set_thetamin(-70)
ax.set_thetamax(70)
ax.set_ylim(0, MAX_DISTANCE)

ax.set_title(
    f"Ultrasonic Radar - {SCENARIO}"
)

points = ax.scatter([], [], c="red", s=35)

status_text = fig.text(
    0.5, 0.04,
    "Waiting for complete scan...",
    ha="center",
    fontsize=14,
    fontweight="bold"
)

scan_number = 0
scan = {}
recording = False
start_angle = None


def finish_scan(scan, points_writer, summary_writer):
    global scan_number

    scan_number += 1

    filtered = spatial_median_filter(scan)
    decision, sectors = choose_direction(scan)

    valid_count = sum(
        value is not None for value in scan.values()
    )

    timestamp = time.time()

    for angle in ALL_ANGLES:
        raw_distance = scan.get(angle)
        filtered_distance = filtered.get(angle)

        points_writer.writerow([
            timestamp,
            scan_number,
            angle,
            raw_distance,
            filtered_distance
        ])

    summary_writer.writerow([
        timestamp,
        scan_number,
        valid_count,
        sectors["LEFT"][0],
        sectors["FORWARD"][0],
        sectors["RIGHT"][0],
        round(sectors["LEFT"][1], 3),
        round(sectors["FORWARD"][1], 3),
        round(sectors["RIGHT"][1], 3),
        decision
    ])

    angles = []
    distances = []

    for angle in ALL_ANGLES:
        value = filtered.get(angle)

        if value is not None:
            angles.append(
                math.radians(angle - 90)
            )
            distances.append(value)

    if angles:
        points.set_offsets(
            np.column_stack((angles, distances))
        )
    else:
        points.set_offsets(np.empty((0, 2)))

    status_text.set_text(
        f"Scan {scan_number}: {decision}"
    )

    fig.canvas.draw_idle()

    print(
        f"\nSCAN {scan_number} COMPLETE"
        f" | Valid: {valid_count}/29"
        f" | Decision: {decision}"
    )

    for name, result in sectors.items():
        state, coverage, minimum = result

        print(
            f"  {name}: {state}"
            f" | coverage={coverage:.0%}"
            f" | nearest={minimum}"
        )


# ===== SERIAL COLLECTION =====
try:
    with serial.Serial(PORT, BAUD, timeout=0.2) as arduino:
        time.sleep(2)
        arduino.reset_input_buffer()

        print(f"Running scenario: {SCENARIO}")
        print("Radar running. Close graph to stop.")

        with POINTS_FILE.open("w", newline="") as pf, \
             SUMMARY_FILE.open("w", newline="") as sf:

            points_writer = csv.writer(pf)
            summary_writer = csv.writer(sf)

            points_writer.writerow([
                "timestamp_s",
                "scan_number",
                "angle_deg",
                "raw_temp_corrected_cm",
                "spatial_median_cm"
            ])

            summary_writer.writerow([
                "timestamp_s",
                "scan_number",
                "valid_measurements",
                "left_status",
                "forward_status",
                "right_status",
                "left_coverage",
                "forward_coverage",
                "right_coverage",
                "recommendation"
            ])

            while plt.fignum_exists(fig.number):
                line = arduino.readline().decode(
                    "utf-8", errors="ignore"
                ).strip()

                parts = line.split(",")

                if len(parts) != 5:
                    plt.pause(0.001)
                    continue

                try:
                    angle = int(parts[0])
                    duration = int(parts[1])

                    corrected = (
                        float(parts[4])
                        if parts[4] else None
                    )

                except ValueError:
                    continue

                if angle not in ALL_ANGLES:
                    continue

                valid = (
                    duration > 0
                    and corrected is not None
                    and 2 <= corrected <= MAX_DISTANCE
                )

                distance = corrected if valid else None

                # Wait for a sweep endpoint.
                if not recording:
                    if angle in (MIN_ANGLE, MAX_ANGLE):
                        recording = True
                        start_angle = angle
                        scan = {angle: distance}

                    plt.pause(0.001)
                    continue

                scan[angle] = distance

                # Finish at opposite endpoint.
                end_angle = (
                    MAX_ANGLE
                    if start_angle == MIN_ANGLE
                    else MIN_ANGLE
                )

                if angle == end_angle:
                    finish_scan(
                        scan,
                        points_writer,
                        summary_writer
                    )

                    pf.flush()
                    sf.flush()

                    # Begin next sweep.
                    scan = {angle: distance}
                    start_angle = angle

                plt.pause(0.001)

except KeyboardInterrupt:
    print("\nStopped by user.")

except serial.SerialException as e:
    print(f"\nSerial connection error: {e}")

finally:
    plt.close("all")
    print(f"Points saved to: {POINTS_FILE}")
    print(f"Summary saved to: {SUMMARY_FILE}")
