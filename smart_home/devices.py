# devices.py — Simulated GPIO relay control
# On real Raspberry Pi: swap this with actual RPi.GPIO calls
# Active LOW relay: ON = GPIO.LOW, OFF = GPIO.HIGH

# Device state dictionary (in-memory simulation)
_device_states = {
    "light": False,
    "fan":   False,
    "ac":    False
}

def set_device(device: str, state: bool):
    """Turn a device ON (True) or OFF (False)."""
    if device not in _device_states:
        raise ValueError(f"Unknown device: {device}")
    _device_states[device] = state
    action = "ON" if state else "OFF"
    print(f"[DEVICE] {device.upper()} turned {action}")

    # ── Real Pi code (uncomment when deploying) ──────────────────────────────
    # import RPi.GPIO as GPIO
    # from config import LIGHT_PIN, FAN_PIN, AC_PIN
    # pin_map = {"light": LIGHT_PIN, "fan": FAN_PIN, "ac": AC_PIN}
    # GPIO.output(pin_map[device], GPIO.LOW if state else GPIO.HIGH)
    # ─────────────────────────────────────────────────────────────────────────

def get_state(device: str) -> bool:
    """Return current state of a device."""
    return _device_states.get(device, False)

def get_all_states() -> dict:
    """Return all device states."""
    return dict(_device_states)

def setup_gpio():
    """Initialize GPIO pins — no-op in simulation mode."""
    print("[DEVICE] Running in SIMULATION mode — no real GPIO hardware.")
    # ── Real Pi code (uncomment when deploying) ──────────────────────────────
    # import RPi.GPIO as GPIO
    # from config import LIGHT_PIN, FAN_PIN, AC_PIN
    # GPIO.setmode(GPIO.BCM)
    # GPIO.setwarnings(False)
    # for pin in [LIGHT_PIN, FAN_PIN, AC_PIN]:
    #     GPIO.setup(pin, GPIO.OUT)
    #     GPIO.output(pin, GPIO.HIGH)   # Start with all devices OFF (active LOW)
    # ─────────────────────────────────────────────────────────────────────────

def cleanup_gpio():
    """Clean up GPIO on shutdown — no-op in simulation mode."""
    pass
    # ── Real Pi code (uncomment when deploying) ──────────────────────────────
    # import RPi.GPIO as GPIO
    # GPIO.cleanup()
    # ─────────────────────────────────────────────────────────────────────────
