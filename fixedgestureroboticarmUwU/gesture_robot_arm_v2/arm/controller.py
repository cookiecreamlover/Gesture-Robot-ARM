"""Arm motion logic used by the camera and simulation paths."""
from dataclasses import dataclass
from math import pi
import time


@dataclass
class HandState:
    x: float
    y: float
    palm_size: float
    roll: float
    open_palm: bool


@dataclass
class ArmCommand:
    timestamp: float
    enabled: bool
    emergency_stop: bool
    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0
    roll_rate: float = 0.0


def _deadzone(value: float, amount: float) -> float:
    if abs(value) <= amount:
        return 0.0
    sign = 1.0 if value >= 0 else -1.0
    return sign * (abs(value) - amount) / (1.0 - amount)


def _clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


class ArmController:
    """Turns hand movement relative to a neutral pose into safe small commands."""

    def __init__(self, deadzone=0.18, speed_xy=0.15, speed_z=0.15,
                 speed_depth=0.10, speed_roll=0.40):
        self.deadzone = deadzone
        self.speed_xy = speed_xy
        self.speed_z = speed_z
        self.speed_depth = speed_depth
        self.speed_roll = speed_roll
        self.neutral = None

    def calibrate(self, hand: HandState) -> None:
        self.neutral = hand

    def stop(self) -> ArmCommand:
        return ArmCommand(time.time(), False, True)

    def update(self, hand: HandState) -> ArmCommand:
        if self.neutral is None or not hand.open_palm:
            return self.stop()
        dx = _deadzone(hand.x - self.neutral.x, self.deadzone)
        dy = _deadzone(hand.y - self.neutral.y, self.deadzone)
        depth = _deadzone((hand.palm_size - self.neutral.palm_size) /
                          max(self.neutral.palm_size, 1e-6), self.deadzone)
        roll = (hand.roll - self.neutral.roll + pi) % (2 * pi) - pi
        roll = _deadzone(roll / (pi / 3), self.deadzone)
        return ArmCommand(
            timestamp=time.time(), enabled=True, emergency_stop=False,
            vx=_clamp(dx) * self.speed_xy,
            vy=_clamp(depth) * self.speed_depth,
            vz=_clamp(-dy) * self.speed_z,
            roll_rate=_clamp(roll) * self.speed_roll,
        )
