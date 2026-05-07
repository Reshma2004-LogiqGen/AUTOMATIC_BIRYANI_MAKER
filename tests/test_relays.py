"""
test_relays.py
==============
Hardware verification script. Run this BEFORE connecting any AC mains.

It cycles through every relay channel one at a time, turning each ON
for 2 seconds, then OFF. Listen for the audible 'click' from each
relay - that confirms the GPIO is correctly switching the relay coil.

Usage:
    python3 tests/test_relays.py

Recommended workflow:
    1. Connect Pi GPIO -> relay module (no AC mains yet)
    2. Run this script
    3. Confirm each channel clicks ON then OFF
    4. Use a multimeter in continuity mode to verify the COM<->NO path
       closes when the relay is ON, BEFORE connecting AC.
"""

import sys
import os
import time

# Add parent directory to path so we can import from the project
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import relay_controller as rc


def test_each_relay():
    """Activate each relay one by one for 2 seconds."""
    print("=" * 60)
    print("RELAY HARDWARE TEST - Listen for clicks!")
    print("=" * 60)

    rc.init_relays()

    test_pins = [
        (config.PIN_ROTATION_CW,    "CH1 - Rotation CW"),
        (config.PIN_ROTATION_CCW,   "CH2 - Rotation CCW"),
        (config.PIN_HYDRAULIC_DOWN, "CH3 - Hydraulic DOWN"),
        (config.PIN_HYDRAULIC_UP,   "CH4 - Hydraulic UP"),
        (config.PIN_MIXER,          "CH5 - Mixer"),
        (config.PIN_HEATER,         "CH6 - Heater"),
        (config.PIN_RICE_DISPENSER, "CH7 - Rice Dispenser"),
        (config.PIN_WATER_PUMP,     "CH8 - Water Pump"),
    ]

    for pin, label in test_pins:
        print(f"\nTesting {label} (GPIO {pin})...")
        print("  -> Turning ON")
        rc.relay_on(pin, label)
        time.sleep(2)
        print("  -> Turning OFF")
        rc.relay_off(pin, label)
        time.sleep(0.5)

    print("\n" + "=" * 60)
    print("All relays tested. Did you hear 8 click pairs?")
    print("If any channel did not click, check that GPIO + wiring.")
    print("=" * 60)


def test_interlock():
    """Verify that the interlock prevents both rotation relays ON together."""
    print("\n" + "=" * 60)
    print("INTERLOCK SAFETY TEST")
    print("=" * 60)

    rc.init_relays()

    print("Turning ON CW relay...")
    rc.relay_on(config.PIN_ROTATION_CW, "CW (interlock test)")

    print("Now attempting to turn ON CCW relay (should be BLOCKED)...")
    try:
        rc.relay_on(config.PIN_ROTATION_CCW, "CCW (interlock test)")
        print("FAILED: Interlock did not trigger!")
    except RuntimeError as e:
        print(f"PASS: Interlock blocked it as expected:")
        print(f"      {e}")

    rc.relay_off(config.PIN_ROTATION_CW, "CW (interlock test)")
    print("=" * 60)


def main():
    try:
        test_each_relay()
        test_interlock()
    finally:
        rc.shutdown()


if __name__ == "__main__":
    main()
