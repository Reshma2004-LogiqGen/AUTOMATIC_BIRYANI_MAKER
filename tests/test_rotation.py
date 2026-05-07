"""
test_rotation.py
================
Dry test of the rotation logic. Use this AFTER you've verified each relay
clicks correctly with test_relays.py, but BEFORE connecting AC mains.

This will activate the rotation relays exactly as the real workflow would,
so you can verify with a multimeter (continuity mode) that:
  - When CW is active: COM -> NO path is closed for the White-wire relay
  - When CCW is active: COM -> NO path is closed for the Blue-wire relay

ONLY connect AC mains AFTER this test passes.
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import relay_controller as rc
import rotation


def main():
    print("=" * 60)
    print("ROTATION LOGIC DRY TEST")
    print("=" * 60)
    print()
    print("WARNING: Disconnect AC mains before running this test the")
    print("first time. Use a multimeter on the relay COM/NO terminals")
    print("to verify the switching is working correctly.")
    print()
    input("Press ENTER to continue, or Ctrl+C to abort...")

    rc.init_relays()

    print("\n[1/3] Testing CW rotation (3 seconds)...")
    rotation.rotate_cw(duration=3.0)

    print("\n[2/3] Waiting for safety delay...")
    time.sleep(2)

    print("\n[3/3] Testing CCW rotation (3 seconds)...")
    rotation.rotate_ccw(duration=3.0)

    print("\n" + "=" * 60)
    print("Rotation logic test completed.")
    print("If both directions worked at the relay terminals, you're")
    print("ready to wire AC mains and run a real calibration.")
    print("=" * 60)

    rc.shutdown()


if __name__ == "__main__":
    main()
