"""Output side of the prototype: terminal first, serial when ready."""
import json
import time
from dataclasses import asdict


class DryRun:
    def send(self, command):
        print(json.dumps(asdict(command)), flush=True)

    def close(self):
        pass


class SerialLink:
    def __init__(self, port, baud=115200):
        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("Install pyserial before using serial mode") from exc
        self.connection = serial.Serial(port, baudrate=baud, timeout=0.1)
        time.sleep(2.0)  # allow common Arduino boards to reset

    def send(self, command):
        self.connection.write((json.dumps(asdict(command)) + "\n").encode())

    def close(self):
        self.connection.close()
