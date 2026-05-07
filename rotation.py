"""
rotation.py
===========
Controls the Single Phase AC Motor (Motor 2) for 180-degree rotation.

The motor's direction is controlled by switching AC Live between the
White and Blue motor wires via two relay channels:
  - CH1 (PIN_ROTATION_CW)  -> AC Live to White wire = CW rotation
  - CH2 (PIN_ROTATION_CCW) -> AC Live to Blue wire  = CCW rotation

Rotation is TIME-BASED in Phase 1 (no encoder/limit-switch).
Calibrate ROTATION_TIME_180 in config.py for your machine.
"""

import time

import config
import relay_controller as rc
from logger import get_logger

logger = get_logger(__name__)


def _wait_for_motor_to_stop():
    """Safety delay to let the motor fully stop before reversing direction."""
    delay = config.ROTATION_DIRECTION_SWITCH_DELAY
    logger.debug(f"Waiting {delay}s for motor to stop completely")
    time.sleep(delay)


def rotate_cw(duration: float = None):
    """
    Rotate the machine clockwise (0 -> 180 degrees).

    Args:
        duration: Override rotation time. If None, uses config.ROTATION_TIME_180.
    """
    if duration is None:
        duration = config.ROTATION_TIME_180

    logger.info(f"=== ROTATE CW (180 degrees, duration={duration}s) ===")

    # Make sure CCW is OFF before starting (interlock will also guard this)
    if rc.is_on(config.PIN_ROTATION_CCW):
        logger.warning("CCW relay was ON - turning OFF first")
        rc.relay_off(config.PIN_ROTATION_CCW, "CCW (pre-CW safety off)")
        _wait_for_motor_to_stop()

    try:
        rc.relay_on(config.PIN_ROTATION_CW, "Rotation CW (0 -> 180)")
        time.sleep(duration)
    finally:
        # ALWAYS turn OFF, even if interrupted (Ctrl+C)
        rc.relay_off(config.PIN_ROTATION_CW, "Rotation CW")

    logger.info("=== ROTATE CW completed ===")


def rotate_ccw(duration: float = None):
    """
    Rotate the machine counter-clockwise (180 -> 0 degrees, return home).

    Args:
        duration: Override rotation time. If None, uses config.ROTATION_TIME_180.
    """
    if duration is None:
        duration = config.ROTATION_TIME_180

    logger.info(f"=== ROTATE CCW (180 degrees, duration={duration}s) ===")

    # Make sure CW is OFF before starting
    if rc.is_on(config.PIN_ROTATION_CW):
        logger.warning("CW relay was ON - turning OFF first")
        rc.relay_off(config.PIN_ROTATION_CW, "CW (pre-CCW safety off)")
        _wait_for_motor_to_stop()

    try:
        rc.relay_on(config.PIN_ROTATION_CCW, "Rotation CCW (180 -> 0)")
        time.sleep(duration)
    finally:
        rc.relay_off(config.PIN_ROTATION_CCW, "Rotation CCW")

    logger.info("=== ROTATE CCW completed ===")


def stop_rotation():
    """Immediately stop any rotation in progress."""
    logger.warning("STOP ROTATION")
    rc.relay_off(config.PIN_ROTATION_CW, "CW (manual stop)")
    rc.relay_off(config.PIN_ROTATION_CCW, "CCW (manual stop)")


def calibrate_rotation_time(test_duration: float = 5.0):
    """
    Helper to calibrate ROTATION_TIME_180.

    Runs the motor CW for `test_duration` seconds. Watch the machine and
    note whether it rotated more or less than 180 degrees, then update
    config.ROTATION_TIME_180 accordingly.
    """
    logger.info(f"CALIBRATION: Running CW for {test_duration}s. Observe rotation angle.")
    rotate_cw(duration=test_duration)
    logger.info("CALIBRATION done. Observed angle? Update ROTATION_TIME_180 in config.py.")
