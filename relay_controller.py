"""
relay_controller.py
===================
Low-level relay control with safety interlocks.

Handles:
  - Initialization of all relay GPIO pins
  - ON/OFF logic respecting ACTIVE_LOW vs ACTIVE_HIGH wiring
  - INTERLOCK enforcement (prevents both rotation relays ON together)
  - State tracking
  - Cleanup on exit

CRITICAL SAFETY:
  Never call relay_on() on both ROTATION_CW and ROTATION_CCW pins
  simultaneously. The interlock here enforces this in software, but
  always trust the hardware capacitor wiring too.
"""

import atexit
import time

import config
from gpio_wrapper import GPIO, init_gpio, cleanup_gpio
from logger import get_logger

logger = get_logger(__name__)


# All pins controlled by this module (will be initialized to OFF)
ALL_RELAY_PINS = [
    config.PIN_ROTATION_CW,
    config.PIN_ROTATION_CCW,
    config.PIN_HYDRAULIC_DOWN,
    config.PIN_HYDRAULIC_UP,
    config.PIN_MIXER,
    config.PIN_HEATER,
    config.PIN_RICE_DISPENSER,
    config.PIN_WATER_PUMP,
]

# Pairs of pins that MUST NEVER be ON together.
# Format: (pin_a, pin_b, reason)
INTERLOCK_PAIRS = [
    (config.PIN_ROTATION_CW, config.PIN_ROTATION_CCW,
     "Rotation CW and CCW would short the AC line"),
    (config.PIN_HYDRAULIC_UP, config.PIN_HYDRAULIC_DOWN,
     "Hydraulic UP and DOWN would conflict"),
]

# Track current state of each pin (True = ON, False = OFF)
_relay_state = {pin: False for pin in ALL_RELAY_PINS}

# Track when each relay was turned ON (for max-on-time safety)
_relay_on_since = {pin: None for pin in ALL_RELAY_PINS}

_initialized = False


def _logical_to_gpio_value(state_on: bool) -> int:
    """Convert logical ON/OFF to GPIO HIGH/LOW based on relay polarity."""
    if config.RELAY_ACTIVE_LOW:
        return GPIO.LOW if state_on else GPIO.HIGH
    else:
        return GPIO.HIGH if state_on else GPIO.LOW


def init_relays():
    """Initialize all relay pins as OUTPUT and set them to OFF."""
    global _initialized

    if _initialized:
        logger.debug("Relays already initialized")
        return

    init_gpio()

    off_value = _logical_to_gpio_value(False)

    for pin in ALL_RELAY_PINS:
        GPIO.setup(pin, GPIO.OUT, initial=off_value)
        _relay_state[pin] = False
        _relay_on_since[pin] = None

    _initialized = True
    logger.info(f"All {len(ALL_RELAY_PINS)} relays initialized to OFF state")
    logger.info(f"Relay logic: {'ACTIVE LOW' if config.RELAY_ACTIVE_LOW else 'ACTIVE HIGH'}")


def _check_interlock(pin: int):
    """Raise an error if turning ON `pin` would violate any interlock."""
    if not config.ENABLE_INTERLOCK:
        return

    for pin_a, pin_b, reason in INTERLOCK_PAIRS:
        if pin == pin_a and _relay_state.get(pin_b, False):
            raise RuntimeError(
                f"INTERLOCK VIOLATION: Cannot turn ON pin {pin} - "
                f"pin {pin_b} is currently ON. Reason: {reason}"
            )
        if pin == pin_b and _relay_state.get(pin_a, False):
            raise RuntimeError(
                f"INTERLOCK VIOLATION: Cannot turn ON pin {pin} - "
                f"pin {pin_a} is currently ON. Reason: {reason}"
            )


def relay_on(pin: int, label: str = ""):
    """Turn a relay ON, respecting interlocks."""
    if not _initialized:
        init_relays()

    _check_interlock(pin)

    GPIO.output(pin, _logical_to_gpio_value(True))
    _relay_state[pin] = True
    _relay_on_since[pin] = time.time()
    logger.info(f"Relay ON  | pin={pin} | {label}")


def relay_off(pin: int, label: str = ""):
    """Turn a relay OFF."""
    if not _initialized:
        init_relays()

    GPIO.output(pin, _logical_to_gpio_value(False))
    _relay_state[pin] = False
    _relay_on_since[pin] = None
    logger.info(f"Relay OFF | pin={pin} | {label}")


def all_relays_off():
    """Emergency: turn OFF every relay immediately."""
    logger.warning("ALL RELAYS OFF (emergency / shutdown)")
    for pin in ALL_RELAY_PINS:
        try:
            GPIO.output(pin, _logical_to_gpio_value(False))
            _relay_state[pin] = False
            _relay_on_since[pin] = None
        except Exception as e:
            logger.error(f"Failed to turn off pin {pin}: {e}")


def get_state() -> dict:
    """Return a snapshot of all relay states."""
    return dict(_relay_state)


def is_on(pin: int) -> bool:
    """Check whether a specific pin is currently ON."""
    return _relay_state.get(pin, False)


def shutdown():
    """Clean shutdown - turns all relays OFF and cleans up GPIO."""
    logger.info("Shutting down relay controller")
    all_relays_off()
    cleanup_gpio()


# Ensure relays are turned OFF if program crashes / exits unexpectedly
atexit.register(shutdown)
