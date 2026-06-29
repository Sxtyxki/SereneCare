"""
sensor.py
Abstracts sensor input behind a single Sensor.read() -> dict interface.

SENSOR_MODE = "simulate"  uses elder UI button presses to set state.
SENSOR_MODE = "radar"     reads from LD2410B mmWave radar over serial.
"""

import threading
import time
import numpy as np

SENSOR_MODE = "simulate"

_PRESETS = {
    "normal": {
        "joint_velocity": 0.30, "acceleration": 0.20, "tremor_index": 0.05,
        "posture_angle": 5.0,   "movement_variance": 0.10, "heart_rate_sim": 72.0,
        "lateral_sway": 2.0,    "limb_asymmetry": 0.05,
    },
    "fall": {
        "joint_velocity": 0.04, "acceleration": 1.20, "tremor_index": 0.60,
        "posture_angle": 85.0,  "movement_variance": 0.75, "heart_rate_sim": 130.0,
        "lateral_sway": 20.0,   "limb_asymmetry": 0.80,
    },
    "sos": {
        "joint_velocity": 0.04, "acceleration": 0.65, "tremor_index": 0.55,
        "posture_angle": 42.0,  "movement_variance": 0.48, "heart_rate_sim": 118.0,
        "lateral_sway": 13.0,   "limb_asymmetry": 0.75,
    },
    "water": {
        "joint_velocity": 0.28, "acceleration": 0.22, "tremor_index": 0.06,
        "posture_angle": 6.0,   "movement_variance": 0.11, "heart_rate_sim": 75.0,
        "lateral_sway": 2.2,    "limb_asymmetry": 0.06,
    },
    "medicine": {
        "joint_velocity": 0.28, "acceleration": 0.22, "tremor_index": 0.06,
        "posture_angle": 6.0,   "movement_variance": 0.11, "heart_rate_sim": 74.0,
        "lateral_sway": 2.2,    "limb_asymmetry": 0.06,
    },
    "inactive": {
        "joint_velocity": 0.0,  "acceleration": 0.0,  "tremor_index": 0.02,
        "posture_angle": 30.0,  "movement_variance": 0.0,  "heart_rate_sim": 65.0,
        "lateral_sway": 0.5,    "limb_asymmetry": 0.02,
    },
}

_TRANSIENT = {"fall", "sos", "water", "medicine"}


class Sensor:
    def __init__(self):
        self._state = "normal"
        self._set_at = 0.0
        self._lock = threading.Lock()

    def set_event(self, event: str):
        with self._lock:
            self._state = event if event in _PRESETS else "normal"
            self._set_at = time.time()

    @property
    def last_event(self) -> str:
        with self._lock:
            return self._state

    def read(self) -> dict:
        if SENSOR_MODE == "radar":
            return self._read_radar()
        return self._read_simulate()

    def _read_simulate(self) -> dict:
        with self._lock:
            state = self._state
            if state in _TRANSIENT and time.time() - self._set_at > 10:
                self._state = "normal"
                state = "normal"

        base = dict(_PRESETS[state])
        for key in ("joint_velocity", "acceleration", "heart_rate_sim"):
            base[key] = round(max(0.0, base[key] + np.random.normal(0, 0.02)), 4)
        return base

    def _read_radar(self) -> dict:
        # Swap this body for serial.Serial read from LD2410B
        return dict(_PRESETS["normal"])
