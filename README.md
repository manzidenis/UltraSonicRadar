# Arduino Ultrasonic Radar

## Introduction

**Can a single ultrasonic sensor tell a robot when to move forward, turn, or stop?** This project explores that question with an Arduino, a rotating sensor, and a live radar-style display. By measuring distance at different angles, the prototype builds a view of the space ahead and recommends a direction after each sweep.

The prototype displays and records recommendations. It does not drive a robot or control its wheels.

<img src="hardware%20setup.jpg" alt="Arduino ultrasonic radar hardware setup" width="680">

## Project purpose

The goal is to understand how measurement quality affects obstacle avoidance. A missing echo can leave a gap in the scan. A distance error near the 30 cm threshold can change a recommendation from “go forward” to “stop.” The experiments investigate three questions.

- **Accuracy** — How closely do the measured distances match known distances, and how much does calibration help?
- **Signal quality** — How do temperature compensation, moving averages, and median filters affect the readings?
- **Navigation** — Can the system identify an open path across five obstacle layouts, including one where every direction is blocked?

## Tools and components

| Tool | Role |
| --- | --- |
| Arduino Uno R3 and Arduino IDE | Run the C++ sketch, control the scan, and stream readings over USB serial |
| HC-SR04 ultrasonic distance sensor | Send a sound pulse and measure the echo’s round-trip time |
| SG90 servo motor and Servo library | Rotate the sensor from 20° to 160° in 5° steps |
| DHT11 and DHT sensor library | Measure air temperature so the Arduino can adjust the speed of sound |
| Python 3 and pySerial | Read the Arduino’s data stream at 9,600 baud |
| NumPy and Matplotlib | Process scan data and draw the live polar plot |
| CSV files | Preserve individual measurements and per-scan decisions for analysis |

## How a scan becomes a decision

1. **Measure distance.** At each of 29 angles, the Arduino times the echo. It multiplies the travel time by the speed of sound and divides by two because the pulse travels to the obstacle and back.
2. **Account for temperature.** The Arduino sends both raw and temperature-corrected distances. Python accepts corrected readings between 2 and 300 cm.
3. **Check each direction.** Python groups readings into left, forward, and right sectors. A reading under 30 cm marks a sector as **blocked**. Otherwise, at least 80% of its angles must have valid readings for it to count as **clear**. The rest are **unknown**.
4. **Recommend a move.** The system prefers a clear path ahead. If the front is blocked, it chooses the clear side with the most clearance. If the front is unknown or no clear route remains, it recommends stopping.

The display uses a median filter across neighboring angles to smooth the plot. The decision logic uses the unsmoothed readings so a nearby obstacle still counts even if it appears at only one angle.

## Run a scan

1. Connect the servo to D3, the DHT11 to D2, and the ultrasonic sensor’s trigger and echo to D9 and D10 respectively.
2. Install the Servo and DHT sensor libraries in Arduino IDE and upload [fullSetTest.ino](testingSensor/fullSetTest/fullSetTest.ino).
3. Close the Arduino Serial Monitor. In [radar_visualization.py](radar_visualization.py), set `PORT` to your board’s serial port and give `SCENARIO` a unique name. Reusing a name overwrites that run’s CSV files.
4. From the project directory, install the Python dependencies and start the display.

```sh
python -m pip install numpy matplotlib pyserial
python radar_visualization.py
```

## Experiments and results

### Distance accuracy

Across the 90 readings in the [calibration dataset](radar_experiment2_calibration_results.csv), calibration reduced the mean absolute error from **1.26 cm to 0.13 cm**. This measures the improvement on that dataset. The live navigation script uses temperature-corrected distances.

![Mean absolute distance error before and after calibration](graphs/radar_calibration_mae.png)

The [filtering experiment](graphs/radar_filtering_mae.png) compares five-sample moving averages and medians. The [temperature experiment](graphs/radar_temperature_mae.png) compares raw and temperature-corrected readings.

### Obstacle avoidance

The five saved scenario summaries contain **83 scans**. Each row links to the recorded decisions for that layout.

| Obstacle layout | Saved scans | Recommendation |
| --- | ---: | --- |
| [All directions clear](S1_all_clear_summary.csv) | 28 | Go forward |
| [Only left clear](S2_left_clear_summary.csv) | 17 | Turn left |
| [Only right clear](S3_right_clear_summary.csv) | 13 | Turn right |
| [All directions blocked](S4_all_blocked_summary.csv) | 15 | Stop |
| [Only forward clear](S5_forward_only_summary.csv) | 10 | Go forward |

![Valid radar readings across five obstacle scenarios](graphs/radar_valid_readings_by_scenario.png)

[Calibration, filtering, and temperature plots](graphs/)

## License

The Arduino sketches and Python scripts are available under the [MIT License](LICENSE). Photographs, graphs, and datasets are excluded from this license.
