import tempfile
import unittest
from pathlib import Path

from door_monitor import (
    GYRO_YOUT_H,
    GYRO_ZOUT_H,
    detect_hinge_axis,
    read_saved_state,
    save_state,
    update_door_state,
)


class TestDoorMonitor(unittest.TestCase):
    def test_gravity_auto_detect(self):
        axis, mult, reg = detect_hinge_axis(100, -16384, 50)
        self.assertEqual((axis, mult, reg), ("Y", -1, GYRO_YOUT_H))
        axis, mult, reg = detect_hinge_axis(10, 20, 16384)
        self.assertEqual((axis, mult, reg), ("Z", 1, GYRO_ZOUT_H))

    def test_open_close_and_auto_heal(self):
        st, ang, ev = update_door_state("CLOSED", 0.0, 120.0, 0.55)
        self.assertEqual((st, ev), ("OPEN", "OPENED"))
        st, ang, ev = update_door_state("OPEN", ang, -100.0, 0.50)
        self.assertEqual((st, ev), ("CLOSED", "CLOSED"))
        st, ang, ev = update_door_state("CLOSED", 0.0, -150.0, 0.50)
        self.assertEqual((st, ang, ev), ("CLOSED", 0.0, "AUTO_HEAL_CLOSED"))
        st, ang, ev = update_door_state("OPEN", 85.0, 20.0, 0.50)
        self.assertEqual((st, ang, ev), ("OPEN", 60.0, "AUTO_HEAL_OPEN"))

    def test_deadband_clamps_drift(self):
        st, ang, ev = update_door_state("CLOSED", 3.5, 0.8, 0.02)
        self.assertEqual((st, ang, ev), ("CLOSED", 0.0, None))

    def test_state_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            p = str(Path(td) / "nested" / "door_state.txt")
            self.assertEqual(read_saved_state(p), "CLOSED")
            save_state("OPEN", p)
            self.assertEqual(read_saved_state(p), "OPEN")


if __name__ == "__main__":
    unittest.main()
