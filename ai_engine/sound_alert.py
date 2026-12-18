"""Non-blocking MacBook speaker alerts for the driver-monitoring AI.

Uses macOS' built-in afplay command and generates short WAV patterns with
Python's standard library. No pip package is required.
"""
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave


class SoundAlert:
    SAMPLE_RATE = 22050
    FREQUENCY = 1050
    AMPLITUDE = 0.32

    def __init__(self):
        self.enabled = sys.platform == "darwin" and shutil.which("afplay") is not None
        self.process = None
        self.status = "NORMAL"
        self.temp_dir = None
        self.patterns = {}

        if not self.enabled:
            print("[AUDIO] MacBook audio alerts unavailable (requires macOS and afplay).")
            return

        self.temp_dir = tempfile.mkdtemp(prefix="driver_monitor_alert_")
        self.patterns = {
            # Three short, rapid beeps for drowsiness.
            "DROWSY": [(0.16, 0.10), (0.16, 0.10), (0.16, 0.24)],
            # Two slightly slower beeps for distraction.
            "DISTRACTED": [(0.18, 0.24), (0.18, 0.34)],
        }
        for status, pattern in self.patterns.items():
            self._write_pattern(os.path.join(self.temp_dir, status.lower() + ".wav"), pattern)

    def _write_pattern(self, path, pattern):
        samples = bytearray()
        for beep_seconds, silence_seconds in pattern:
            count = int(self.SAMPLE_RATE * beep_seconds)
            for i in range(count):
                # Short attack/release avoids clicks at the beginning/end.
                edge = min(1.0, i / 180, (count - 1 - i) / 180)
                value = int(32767 * self.AMPLITUDE * max(0.0, edge)
                            * math.sin(2 * math.pi * self.FREQUENCY * i / self.SAMPLE_RATE))
                samples.extend(struct.pack("<h", value))
            samples.extend(b"\x00\x00" * int(self.SAMPLE_RATE * silence_seconds))

        with wave.open(path, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.SAMPLE_RATE)
            wav.writeframes(samples)

    def _stop(self):
        if self.process is not None:
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=0.25)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait()
            self.process = None

    def update(self, status):
        """Call once per camera frame. Alerts repeat while status is active."""
        status = status if status in ("DROWSY", "DISTRACTED") else "NORMAL"

        if status != self.status:
            self._stop()
            self.status = status

        if not self.enabled or status == "NORMAL":
            return

        if self.process is None or self.process.poll() is not None:
            audio_path = os.path.join(self.temp_dir, status.lower() + ".wav")
            try:
                self.process = subprocess.Popen(
                    ["afplay", audio_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except OSError as exc:
                print("[AUDIO] Could not play alert:", exc)
                self.enabled = False

    def close(self):
        self._stop()
        if self.temp_dir:
            shutil.rmtree(self.temp_dir, ignore_errors=True)
            self.temp_dir = None
