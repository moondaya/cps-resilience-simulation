"""The 15 attack scenarios: which system is attacked, and how.

Each attack is a function of a Situation. It returns a pair:
    x         the real state of the system after a direct physical action, if there is one
    reported  the value that the controller receives instead of the real one
"""
from dataclasses import dataclass
from typing import Callable

ATTACK_STEP = 40


@dataclass
class Situation:
    k: int                  # current step
    x: float                # real state of the system
    target: float           # value that the controller tries to keep
    recorded: list          # sensor values recorded while the system worked normally
    last_reported: float    # last value that the controller received
    random: Callable        # returns a random number from 0 to 1

    @property
    def since_attack(self):
        return self.k - ATTACK_STEP


@dataclass(frozen=True)
class Scenario:
    number: int
    name: str
    unit: str
    target: float           # target value
    alpha: float            # how strongly the controller reacts
    sigma: float            # size of the random disturbances
    threshold: float        # alarm limit
    attack_type: str
    description: str
    attack: Callable
    push: float = 0.0       # extra physical change in each step of the attack
    forced: tuple = None    # (rate, level): the attacker drives the system to this level


def dos_blackout(s):
    """The reading of step 40 is the last one until step 70. The controller keeps using it."""
    connected = s.k == ATTACK_STEP or s.k > 70
    return s.x, (s.x if connected else s.last_reported)


def packet_loss(s):
    return s.x, (s.last_reported if s.random() < 0.75 else s.x)


SCENARIOS = {s.number: s for s in [
    Scenario(1, "Water reservoir level", "m", 10.0, 0.20, 0.08, 1.5,
             "False data injection", "sensor shows 3 m too much",
             lambda s: (s.x, s.x + 3.0)),
    Scenario(2, "Conveyor belt motor", "rad/s", 15.0, 0.15, 0.05, 1.2,
             "Replay + physical", "old readings (steps 10-39) are replayed while a brake stops the motor",
             lambda s: (0.4 * s.x, s.recorded[10 + s.since_attack % 30])),
    Scenario(3, "Thermal gas valve", "°C", 120.0, 0.25, 0.12, 2.0,
             "Command injection", "valve is forced open and the sensor shows 8 °C too little",
             lambda s: (s.x, s.x - 8.0), push=2.5),
    Scenario(4, "Smart grid inverter", "Hz", 50.0, 0.30, 0.02, 0.5,
             "Denial of service", "no new data from step 40 to 70",
             dos_blackout),
    Scenario(5, "Pipeline level sensor", "m", 5.0, 0.10, 0.04, 0.8,
             "False data injection", "sensor error grows slowly by 0.04 m per step",
             lambda s: (s.x, s.x + 0.04 * s.since_attack)),
    Scenario(6, "Hydraulic coolant pump", "bar", 8.0, 0.22, 0.07, 1.3,
             "Replay + physical", "one old reading is repeated while the pump slows down",
             lambda s: (0.85 * s.x, s.recorded[35])),
    Scenario(7, "Air flow damper", "m³/min", 30.0, 0.18, 0.09, 1.4,
             "False data injection", "sensor error jumps between +2.5 and -2.5",
             lambda s: (s.x, s.x + 2.5 * (-1) ** s.k)),
    Scenario(8, "Warehouse lift", "m", 25.0, 0.28, 0.15, 2.5,
             "Denial of service", "75 % of the data packets are lost",
             packet_loss),
    Scenario(9, "Clean water supply pump", "l/s", 12.0, 0.12, 0.06, 1.1,
             "False data injection", "sensor error grows by 1.5 % per step",
             lambda s: (s.x, s.x * 1.015 ** s.since_attack)),
    Scenario(10, "HVAC climate control", "°C", 21.0, 0.08, 0.10, 1.0,
             "Replay + physical", "sensor is frozen at the target while the heater is stuck on",
             lambda s: (s.x + 1.2, s.target), forced=(0.3, 35.0)),
    Scenario(11, "High-pressure steam line", "PSI", 200.0, 0.35, 0.20, 3.5,
             "False data injection", "sensor shows only 60 % of the pressure",
             lambda s: (s.x, 0.60 * s.x)),
    Scenario(12, "Assembly robot arm", "°", 90.0, 0.40, 0.03, 0.6,
             "Denial of service", "signal is cut off, the controller reads 0",
             lambda s: (s.x, 0.0)),
    Scenario(13, "Chemical mixing agitator", "RPM", 60.0, 0.14, 0.11, 1.6,
             "False data injection", "sensor shows 6 RPM too much at every fifth step",
             lambda s: (s.x, s.x + (6.0 if s.since_attack % 5 == 0 else 0.0))),
    Scenario(14, "Natural gas substation valve", "bar", 45.0, 0.16, 0.08, 1.2,
             "Replay + physical", "start-up readings are replayed while the valve closes",
             lambda s: (0.1 * s.x, s.recorded[s.since_attack % 25])),
    Scenario(15, "Steam turbine governor", "RPM", 3000.0, 0.20, 0.50, 5.0,
             "False data injection", "sensor shows 12 RPM too little",
             lambda s: (s.x, s.x - 12.0)),
]}
