"""
recipes.py
==========
High-level cooking sequences. These chain the individual modules
(rotation, hydraulic, mixer, heater) into complete biryani recipes.

PHASE 1: Only the rotation portion is functional. Other steps are
manually performed. This file is scaffolded for Phase 2/3 when the
remaining hardware is wired.

Add your own recipes here as the project evolves.
"""

import time

import config
import relay_controller as rc
import rotation
import hydraulic
import mixer
import heater
from logger import get_logger

logger = get_logger(__name__)


def cook_chicken_biryani(
    cook_time_seconds: float = 900.0,
    mix_time_seconds: float = 30.0,
):
    """
    Complete chicken biryani cooking sequence (Phase 2/3 - full automation).

    Steps:
      1. Lower rice bowl
      2. (Manual or auto) Pour rice + water + chicken marination
      3. Mix marination using mixing motor
      4. Heat to cook rice
      5. Rotate 180 degrees to pour cooked rice over curry
      6. Wait briefly for rice to drop
      7. Rotate back 180 degrees to home position

    NOTE: In Phase 1, only steps 5 & 7 are automated. The rest must be
    triggered manually via the CLI commands one by one.
    """
    logger.info("########## CHICKEN BIRYANI - START ##########")

    try:
        # Step 1: Lower the rice bowl
        logger.info("Step 1/6: Lowering rice bowl")
        hydraulic.bowl_down()

        # Step 2: User manually pours ingredients (or auto-dispense in Phase 3)
        logger.info("Step 2/6: WAITING for rice + water + marination to be added")
        input("Press ENTER once ingredients are in the rice bowl...")

        # Step 3: Mix marination
        logger.info("Step 3/6: Mixing marination")
        mixer.mix_for_duration(mix_time_seconds)

        # Step 4: Cook rice
        logger.info("Step 4/6: Cooking rice")
        heater.cook_for_duration(cook_time_seconds)

        # Step 5: Rotate to pour rice over curry
        logger.info("Step 5/6: Rotating 180 degrees to pour rice over curry")
        rotation.rotate_cw()

        # Brief pause for rice to drop fully
        logger.info("Waiting 5 seconds for rice to drop")
        time.sleep(5)

        # Step 6: Return to home position
        logger.info("Step 6/6: Returning to home position")
        rotation.rotate_ccw()

        logger.info("########## CHICKEN BIRYANI - COMPLETE ##########")

    except Exception as e:
        logger.error(f"Recipe failed: {e}", exc_info=True)
        rc.all_relays_off()
        raise
