"""Small tests for the gesture mapping; no camera or arm is needed."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arm.controller import ArmController, HandState


class GestureMappingTests(unittest.TestCase):
    def make_controller(self):
        controller = ArmController(deadzone=0.10, speed_xy=1.0, speed_z=1.0,
                                   speed_depth=1.0, speed_roll=1.0)
        controller.calibrate(HandState(0.5, 0.5, 0.10, 0.0, True))
        return controller

    def test_right_and_up(self):
        command = self.make_controller().update(
            HandState(0.8, 0.2, 0.10, 0.0, True))
        self.assertGreater(command.vx, 0)
        self.assertGreater(command.vz, 0)

    def test_diagonal_uses_two_axes(self):
        command = self.make_controller().update(
            HandState(0.8, 0.2, 0.10, 0.0, True))
        self.assertNotEqual(command.vx, 0)
        self.assertNotEqual(command.vz, 0)

    def test_roll_changes_end_effector(self):
        command = self.make_controller().update(
            HandState(0.5, 0.5, 0.10, 0.5, True))
        self.assertGreater(command.roll_rate, 0)

    def test_fist_stops(self):
        command = self.make_controller().update(
            HandState(0.8, 0.5, 0.10, 0.0, False))
        self.assertTrue(command.emergency_stop)
        self.assertFalse(command.enabled)


if __name__ == "__main__":
    unittest.main()
