"""
hydraulic.py
============
Controls the hydraulic lifting mechanism for the rice bowl (UP / DOWN).

PHASE 1 STATUS: Manual operation. The functions here are scaffolded for
Phase 2 when the hydraulic solenoid valves are wired through relay CH3/CH4.

To enable in Phase 2:
  1. Wire hydraulic UP solenoid to relay CH4 (PIN_HYDRAULIC_UP)
  2. Wire hydraulic DOWN solenoid to relay CH3 (PIN_HYDRAULIC_DOWN)
  3. Set HYDRAULIC_DOWN_TIME and HYDRAULIC_UP_TIME in config.py
  4. Add limit switches for accurate end-stop detection
"""

import time

import config
import relay_controller as rc
from logger import get_logger

logger = get_logger(__name__)


def bowl_down(duration: float = None):
    """
    Lower the rice bowl using hydraulic.

    Args:
        duration: How long to keep solenoid activated. Defaults to config value.
    """
    if duration is None:
        duration = config.HYDRAULIC_DOWN_TIME

    logger.info(f"=== BOWL DOWN (duration={duration}s) ===")

    # Safety: ensure UP solenoid is off
    if rc.is_on(config.PIN_HYDRAULIC_UP):
        rc.relay_off(config.PIN_HYDRAULIC_UP, "Hydraulic UP (safety)")
        time.sleep(0.5)

    try:
        rc.relay_on(config.PIN_HYDRAULIC_DOWN, "Hydraulic DOWN")
        time.sleep(duration)
    finally:
        rc.relay_off(config.PIN_HYDRAULIC_DOWN, "Hydraulic DOWN")

    logger.info("=== BOWL DOWN completed ===")


def bowl_up(duration: float = None):
    """Raise the rice bowl using hydraulic."""
    if duration is None:
        duration = config.HYDRAULIC_UP_TIME

    logger.info(f"=== BOWL UP (duration={duration}s) ===")

    if rc.is_on(config.PIN_HYDRAULIC_DOWN):
        rc.relay_off(config.PIN_HYDRAULIC_DOWN, "Hydraulic DOWN (safety)")
        time.sleep(0.5)

    try:
        rc.relay_on(config.PIN_HYDRAULIC_UP, "Hydraulic UP")
        time.sleep(duration)
    finally:
        rc.relay_off(config.PIN_HYDRAULIC_UP, "Hydraulic UP")

    logger.info("=== BOWL UP completed ===")


def stop_hydraulic():
    """Stop any hydraulic motion immediately."""
    logger.warning("STOP HYDRAULIC")
    rc.relay_off(config.PIN_HYDRAULIC_UP, "Hydraulic UP (stop)")
    rc.relay_off(config.PIN_HYDRAULIC_DOWN, "Hydraulic DOWN (stop)")
