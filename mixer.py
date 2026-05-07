"""
mixer.py
========
Controls the mixing motor that rotates a plate to mix chicken marination
inside the rice bowl.

PHASE 1 STATUS: Manual.
PHASE 2: Wired through relay CH5 (PIN_MIXER).
"""

import time

import config
import relay_controller as rc
from logger import get_logger

logger = get_logger(__name__)


def mix_start():
    """Start the mixing motor."""
    logger.info("=== MIXER ON ===")
    rc.relay_on(config.PIN_MIXER, "Mixing motor")


def mix_stop():
    """Stop the mixing motor."""
    logger.info("=== MIXER OFF ===")
    rc.relay_off(config.PIN_MIXER, "Mixing motor")


def mix_for_duration(duration: float = None):
    """Run the mixer for a specific duration, then stop."""
    if duration is None:
        duration = config.DEFAULT_MIX_TIME

    logger.info(f"Mixing for {duration} seconds")
    try:
        mix_start()
        time.sleep(duration)
    finally:
        mix_stop()
