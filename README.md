# Cyber-attacks on control systems – a simulation

Coursework for the course *Security of Distributed Information Systems* (Lviv Polytechnic National University, group ITM-11).
Topic: *Cyber resilience and continuity of distributed systems*.

Factories, power grids and water systems are controlled by computers. This program simulates 15 such systems and shows what happens when an attacker changes the sensor data, repeats old data, blocks the network or acts on the machine itself.

![Scenario 6](results/scenario_06.png)

*Scenario 6: the attacker repeats an old reading. The real pressure (red) falls to almost zero, but the controller (blue) sees a normal value.*

> The program is only a mathematical model for learning. It does not connect to real systems.

## How it works

In each step, the controller reads the sensor and corrects the system:

```
x[k] = x[k-1] + α · (target − reported value) + random disturbance
```

- The simulation has 100 steps, and the attack starts at **step 40**.
- A **model** calculates how the system should behave without an attack.
- An alarm is raised when the difference from the model reaches the limit.

The program measures two differences:

| Difference | Question |
|---|---|
| **Real deviation:** model − real state | How large is the damage? |
| **Visible deviation:** model − reported value | Could a detector notice the attack from the sensor data? |

They are often not the same, because the attacker changes exactly the data that the detector uses.

## Results

"Steps" are counted from the start of the attack.

| # | System | Attack | Real state passes the limit (steps) | Visible in sensor data (steps) | Largest deviation |
|---|---|---|---|---|---|
| 1 | Water reservoir level | False data injection | 3 | 0 | 3 m |
| 2 | Conveyor belt motor | Replay + physical | 0 | 0 | 15.0009 rad/s |
| 3 | Thermal gas valve | Command injection | 0 | 0 | 18 °C |
| 4 | Smart grid inverter | Denial of service | never | never | 0.29 Hz |
| 5 | Pipeline level sensor | False data injection | 29 | never | 2.0007 m |
| 6 | Hydraulic coolant pump | Replay + physical | 1 | never | 7.8992 bar |
| 7 | Air flow damper | False data injection | never | 0 | 0.45 m³/min |
| 8 | Warehouse lift | Denial of service | never | never | 0.9967 m |
| 9 | Clean water supply pump | False data injection | 12 | 11 | 6.7856 l/s |
| 10 | HVAC climate control | Replay + physical | 0 | 0 | 17.208 °C |
| 11 | High-pressure steam line | False data injection | 0 | 0 | 133.452 PSI |
| 12 | Assembly robot arm | Denial of service | 0 | 0 | 2159.92 ° |
| 13 | Chemical mixing agitator | False data injection | never | 0 | 1.586 RPM |
| 14 | Natural gas substation valve | Replay + physical | 0 | 0 | 44.831 bar |
| 15 | Steam turbine governor | False data injection | 2 | 0 | 12 RPM |

**What the results show**

- **Slow attacks are dangerous.** In scenario 5, the sensor error grows so slowly that it never becomes visible, while the real level falls by 2 m.
- **Replay can hide everything.** In scenario 6, the pump almost stops and the sensor data never reaches the limit.
- **Replay fails when the old data does not fit.** In scenarios 2 and 14, the attacker repeats readings from the start-up phase, so the difference is visible at once.
- **Losing data is not always a disaster.** In scenarios 4 and 8, the system was stable before the attack and stays within the limit.
- **One sensor is not enough.** A second, independent measurement would show the hidden attacks.

The results depend a little on the random disturbances. With 500 different random seeds, scenario 10 became visible in the sensor data in only 30 % of the runs, and scenarios 4 and 8 passed the limit in 4 % of the runs.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

## Running

```bash
python cps_resilience.py 5              # numbers and a chart for scenario 5
python cps_resilience.py 5 --save       # save the chart in results/
python cps_resilience.py all --save     # all charts and the table summary.csv
python cps_resilience.py 8 --seed 7     # other random disturbances
python -m unittest -v                   # tests
```

## Files

| File | Content |
|---|---|
| `scenarios.py` | the 15 systems and their attacks |
| `cps_resilience.py` | simulation, alarms, charts and command line |
| `test_cps_resilience.py` | 8 tests |
| `results/` | charts of all scenarios and `summary.csv` |

## Changes since the first version

The first commit holds the original coursework program. The current version:

- **starts every attack at step 40.** In the original, scenarios 3 and 10 were already changed from the first step
- **no longer changes older values** in scenarios 2, 6, 10 and 14, where the damage appeared one step too early in the charts
- **adds the deviation that is visible in the sensor data**
- runs all scenarios with one command, instead of changing the number in the code
- adds tests, a results table and charts with the reported values

In the other scenarios, the results are the same as in the original.

## Limits

- The systems are strongly simplified: one value, a simple controller and no physical limits. For example, the robot arm in scenario 12 "turns" by more than 2,000°, which a real arm cannot do.
- The model knows the random disturbances exactly, so there are no false alarms. A real detector has to deal with them.
- The numbers show how the attacks work. They do not describe real installations.

## Author

Aihiun Ateshohlu, group ITM-11, Lviv Polytechnic National University, 2026.

AI tools were used to improve the code after the first version and to write the tests and this README.
