"""
heater.py
=========
Controls the internal heater built into the rice bowl.

PHASE 1 STATUS: Manual switching.
PHASE 2: Wired through relay CH6 (PIN_HEATER).
PHASE 2+: Add temperature sensor (DS18B20 / thermocouple) for closed-loop
         control and overheat protection.

CRITICAL: The heater is a high-current AC load. Make sure your relay
channel is rated for the heater's full current draw plus 25% margin.
Also add a thermal fuse on the heater itself for hardware safety.
"""

import time

import config
import relay_controller as rc
from logger import get_logger

logger = get_logger(__name__)


def heater_on():
    """Turn the heater ON."""
    logger.info("=== HEATER ON ===")
    rc.relay_on(config.PIN_HEATER, "Internal heater")


def heater_off():
    """Turn the heater OFF."""
    logger.info("=== HEATER OFF ===")
    rc.relay_off(config.PIN_HEATER, "Internal heater")


def cook_for_duration(duration: float = None):
    """
    Turn heater ON for a specific cooking duration, then OFF.

    Args:
        duration: Cooking time in seconds. Defaults to config.DEFAULT_COOK_TIME.
    """
    if duration is None:
        duration = config.DEFAULT_COOK_TIME

    minutes = duration / 60.0
    logger.info(f"Cooking for {duration} seconds ({minutes:.1f} minutes)")

    try:
        heater_on()
        # Log progress every minute
        elapsed = 0
        while elapsed < duration:
            sleep_chunk = min(60.0, duration - elapsed)
            time.sleep(sleep_chunk)
            elapsed += sleep_chunk
            logger.info(f"Cooking progress: {elapsed:.0f}s / {duration:.0f}s")
    finally:
        heater_off()

    logger.info("Cooking completed")
