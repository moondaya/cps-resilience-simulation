"""LPU - Cyber-attacks on industrial control systems: a simulation of 15 scenarios.

Coursework for "Безпека розподілених інформаційних систем".

    python cps_resilience.py 5             show scenario 5: numbers and a chart
    python cps_resilience.py 5 --save      save the chart instead of showing it
    python cps_resilience.py all --save    all scenarios: charts and a summary table
"""
import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from scenarios import ATTACK_STEP, SCENARIOS, Situation

STEPS = 100
SEED = 42


@dataclass
class Result:
    nominal: np.ndarray         # model: how the system should behave without an attack
    actual: np.ndarray          # real state of the attacked system
    reported: np.ndarray        # values that the controller received
    deviation: np.ndarray       # |model - real state|: the physical damage
    sensor_gap: np.ndarray      # |model - reported value|: what a detector can see


def simulate(scenario, seed=SEED, attacked=True):
    """Run one scenario. The controller corrects the state by alpha * (target - reported value)."""
    rng = np.random.RandomState(seed)
    noise = rng.normal(0, scenario.sigma, STEPS)
    nominal, actual, reported = np.zeros(STEPS), np.zeros(STEPS), np.zeros(STEPS)

    for k in range(1, STEPS):
        nominal[k] = nominal[k - 1] + scenario.alpha * (scenario.target - nominal[k - 1]) + noise[k]

    for k in range(1, STEPS):
        x = seen = actual[k - 1]
        under_attack = attacked and k >= ATTACK_STEP
        if under_attack:
            x, seen = scenario.attack(Situation(k, x, scenario.target, nominal, reported[k - 1], rng.uniform))
        reported[k] = seen

        if under_attack and scenario.forced:        # the attacker controls the system directly
            rate, level = scenario.forced
            actual[k] = x + rate * (level - x) + noise[k]
        else:
            actual[k] = x + scenario.alpha * (scenario.target - seen) + noise[k]
            if under_attack:
                actual[k] += scenario.push

    deviation = np.abs(nominal - actual)
    sensor_gap = np.zeros(STEPS)
    sensor_gap[1:] = np.abs(nominal[:-1] - reported[1:])    # the reading in step k shows the state k - 1
    return Result(nominal, actual, reported, deviation, sensor_gap)


def first_alarm(values, threshold):
    """First step after the attack where the value reaches the threshold, or None."""
    above = np.flatnonzero(values[ATTACK_STEP:] >= threshold)
    return ATTACK_STEP + int(above[0]) if above.size else None


def summary(scenario, result):
    damage = first_alarm(result.deviation, scenario.threshold)
    visible = first_alarm(result.sensor_gap, scenario.threshold)
    return {
        "scenario": scenario.number,
        "system": scenario.name,
        "attack": scenario.attack_type,
        "threshold": scenario.threshold,
        "limit_passed_after": "" if damage is None else damage - ATTACK_STEP,
        "visible_in_sensor_after": "" if visible is None else visible - ATTACK_STEP,
        "peak_deviation": round(float(result.deviation[ATTACK_STEP:].max()), 4),
        "unit": scenario.unit,
    }


def steps_text(value):
    return "never" if value == "" else f"after {value} step{'' if value == 1 else 's'}"


def print_report(scenario, row):
    print(f"Scenario {scenario.number}: {scenario.name}")
    print(f"  Attack:                      {scenario.attack_type} - {scenario.description}")
    print(f"  Alarm limit:                 {scenario.threshold} {scenario.unit}")
    print(f"  Real state passes the limit: {steps_text(row['limit_passed_after'])}")
    print(f"  Visible in sensor data:      {steps_text(row['visible_in_sensor_after'])}")
    print(f"  Largest deviation:           {row['peak_deviation']} {scenario.unit}\n")


def draw(scenario, result):
    import matplotlib.pyplot as plt

    time = np.arange(STEPS)
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)

    top.plot(time, result.nominal, "g--", linewidth=2, label="Model: without attack")
    top.plot(time, result.actual, "r-", linewidth=2, label="Real state")
    top.plot(time[1:], result.reported[1:], color="tab:blue", linewidth=1, alpha=0.7,
             label="Value the controller receives")
    top.set_title(f"Scenario {scenario.number}: {scenario.name}\n{scenario.attack_type}: {scenario.description}")
    top.set_ylabel(f"{scenario.name} ({scenario.unit})")

    bottom.plot(time, result.deviation, "r-", linewidth=2, label="Real deviation from the model")
    bottom.plot(time, result.sensor_gap, color="tab:blue", linewidth=1.5, label="Deviation visible in sensor data")
    bottom.axhline(scenario.threshold, color="black", linestyle="--", label=f"Alarm limit ({scenario.threshold})")
    bottom.set_xlabel("Step")
    bottom.set_ylabel(f"Deviation ({scenario.unit})")

    for axis in (top, bottom):
        axis.axvline(ATTACK_STEP, color="grey", linestyle=":", linewidth=2, label="Attack starts")
        axis.grid(True, linestyle=":", alpha=0.6)
        axis.legend(loc="best", fontsize=8)
    figure.tight_layout()
    return figure


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simulation of cyber-attacks on control systems")
    parser.add_argument("scenario", help="number from 1 to 15, or all")
    parser.add_argument("--save", action="store_true", help="save charts and table instead of showing a window")
    parser.add_argument("--folder", type=Path, default=Path("results"), help="folder for saved files")
    parser.add_argument("--seed", type=int, default=SEED, help="number for the random disturbances")
    args = parser.parse_args(argv)

    if args.scenario == "all":
        chosen = list(SCENARIOS.values())
    elif args.scenario.isdecimal() and int(args.scenario) in SCENARIOS:
        chosen = [SCENARIOS[int(args.scenario)]]
    else:
        parser.error("choose a scenario from 1 to 15, or all")

    if args.save:
        import matplotlib
        matplotlib.use("Agg")                       # works without a screen
        args.folder.mkdir(parents=True, exist_ok=True)
    import matplotlib.pyplot as plt

    rows = []
    for scenario in chosen:
        result = simulate(scenario, args.seed)
        rows.append(summary(scenario, result))
        print_report(scenario, rows[-1])
        figure = draw(scenario, result)
        if args.save:
            figure.savefig(args.folder / f"scenario_{scenario.number:02d}.png", dpi=90)
            plt.close(figure)

    if args.save:
        if len(rows) > 1:
            with open(args.folder / "summary.csv", "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
        print(f"Saved in: {args.folder}")
    else:
        plt.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
