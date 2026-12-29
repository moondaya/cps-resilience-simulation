import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import numpy as np

from cps_resilience import first_alarm, main, simulate, summary
from scenarios import ATTACK_STEP, SCENARIOS

# Results of the original program: steps until the limit is passed, and the largest deviation.
# Scenarios 3 and 10 are not here, because their attack started too early in the original.
# For 2, 6 and 14 only the steps are compared, because the original also changed older values.
ORIGINAL = {
    1: (3, 3.0), 2: (0, None), 4: ("", 0.29), 5: (29, 2.0007), 6: (1, None), 7: ("", 0.45),
    8: ("", 0.9967), 9: (12, 6.7856), 11: (0, 133.4515), 12: (0, 2159.9186), 13: ("", 1.586),
    14: (0, None), 15: (2, 12.0),
}


class TestSimulation(unittest.TestCase):
    def test_same_results_as_the_original_program(self):
        for number, (steps, peak) in ORIGINAL.items():
            with self.subTest(scenario=number):
                scenario = SCENARIOS[number]
                row = summary(scenario, simulate(scenario))
                self.assertEqual(row["limit_passed_after"], steps)
                if peak is not None:
                    self.assertAlmostEqual(row["peak_deviation"], peak, places=4)

    def test_nothing_changes_before_the_attack(self):
        for scenario in SCENARIOS.values():
            with self.subTest(scenario=scenario.number):
                result = simulate(scenario)
                self.assertEqual(result.deviation[:ATTACK_STEP].max(), 0)
                self.assertEqual(result.sensor_gap[:ATTACK_STEP].max(), 0)

    def test_no_alarm_without_an_attack(self):
        for scenario in SCENARIOS.values():
            result = simulate(scenario, attacked=False)
            np.testing.assert_array_equal(result.actual, result.nominal)

    def test_constant_sensor_error_moves_the_system_by_the_same_amount(self):
        """The controller corrects an error that does not exist: +3 m in the sensor gives -3 m in the tank."""
        result = simulate(SCENARIOS[1])
        self.assertAlmostEqual(result.actual[-1] - result.nominal[-1], -3.0, places=4)

    def test_replay_hides_the_damage(self):
        """Scenario 6: the pressure falls to almost zero, but the sensor data looks normal."""
        scenario = SCENARIOS[6]
        for seed in range(50):
            result = simulate(scenario, seed)
            self.assertLess(result.actual[-1], 1)
            self.assertIsNone(first_alarm(result.sensor_gap, scenario.threshold))

    def test_same_seed_gives_same_result(self):
        for scenario in SCENARIOS.values():
            np.testing.assert_array_equal(simulate(scenario, 7).actual, simulate(scenario, 7).actual)
        self.assertFalse(np.array_equal(simulate(SCENARIOS[8], 1).actual, simulate(SCENARIOS[8], 2).actual))


class TestProgram(unittest.TestCase):
    def test_saved_files(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["all", "--save", "--folder", folder]), 0)
            self.assertEqual(len(list(Path(folder).glob("scenario_*.png"))), 15)
            lines = (Path(folder) / "summary.csv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 16)

    def test_wrong_scenario(self):
        for value in ("0", "16", "abc"):
            with self.subTest(value=value), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    main([value])


if __name__ == "__main__":
    unittest.main()
