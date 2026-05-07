"""
gpio_wrapper.py
===============
GPIO abstraction layer.

On a real Raspberry Pi -> uses RPi.GPIO library.
On a laptop / dev machine -> uses a mock that just prints actions.

This allows testing the logic on any computer without hardware.
Set SIMULATION_MODE = True in config.py to force the mock.
"""

import config
from logger import get_logger

logger = get_logger(__name__)

# Try to import real GPIO; fall back to mock if unavailable or simulation mode
GPIO = None
USING_MOCK = False

if not config.SIMULATION_MODE:
    try:
        import RPi.GPIO as GPIO  # type: ignore
        logger.info("Using real RPi.GPIO library")
    except (ImportError, RuntimeError):
        logger.warning("RPi.GPIO not available - falling back to MOCK GPIO")
        USING_MOCK = True
else:
    logger.info("SIMULATION_MODE enabled - using MOCK GPIO")
    USING_MOCK = True


# ---------------------------------------------------------------
# Mock GPIO implementation (used on non-Pi machines or in tests)
# ---------------------------------------------------------------
class MockGPIO:
    BCM = "BCM"
    OUT = "OUT"
    IN = "IN"
    HIGH = 1
    LOW = 0
    PUD_UP = "PUD_UP"
    PUD_DOWN = "PUD_DOWN"

    _pin_states = {}
    _mode = None

    @classmethod
    def setmode(cls, mode):
        cls._mode = mode
        logger.debug(f"[MOCK] GPIO.setmode({mode})")

    @classmethod
    def setwarnings(cls, flag):
        logger.debug(f"[MOCK] GPIO.setwarnings({flag})")

    @classmethod
    def setup(cls, pin, mode, initial=None, pull_up_down=None):
        cls._pin_states[pin] = initial if initial is not None else 0
        logger.debug(f"[MOCK] GPIO.setup(pin={pin}, mode={mode}, initial={initial})")

    @classmethod
    def output(cls, pin, value):
        cls._pin_states[pin] = value
        logger.debug(f"[MOCK] GPIO.output(pin={pin}, value={value})")

    @classmethod
    def input(cls, pin):
        return cls._pin_states.get(pin, 0)

    @classmethod
    def cleanup(cls, pin=None):
        if pin is None:
            cls._pin_states.clear()
        else:
            cls._pin_states.pop(pin, None)
        logger.debug(f"[MOCK] GPIO.cleanup({pin})")


if USING_MOCK:
    GPIO = MockGPIO


def init_gpio():
    """Initialize GPIO - call once at startup."""
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    logger.info("GPIO initialized (BCM mode)")


def cleanup_gpio():
    """Cleanup all GPIO - call at shutdown."""
    GPIO.cleanup()
    logger.info("GPIO cleaned up")
