"""
main.py
=======
Interactive CLI for the Automatic Biryani Maker.

Phase 1 - Manual command-based control. Run this on the Pi terminal:

    python3 main.py

Then issue commands one by one. Type 'help' to see all commands.

Available commands (Phase 1):
    rotate_cw       - Rotate machine 180 degrees clockwise
    rotate_ccw      - Rotate machine 180 degrees counter-clockwise (return)
    stop            - Emergency stop - turn OFF all relays
    status          - Show current state of all relays
    calibrate <s>   - Run motor for <s> seconds for rotation timing calibration
    help            - Show this help
    exit / quit     - Exit the program safely

Future Phase 2 commands (uncomment when wired):
    bowl_down       - Lower rice bowl via hydraulic
    bowl_up         - Raise rice bowl via hydraulic
    mix <seconds>   - Run mixing motor for N seconds
    heat <seconds>  - Heat for N seconds
    cook_full       - Run the complete biryani cooking sequence
"""

import sys
import time

import config
import relay_controller as rc
import rotation
import hydraulic
import mixer
import heater
from logger import get_logger

logger = get_logger("main")


BANNER = r"""
=============================================================
   AUTOMATIC BIRYANI MAKER - Control Console
   Logiq Gen | Phase 1 (Manual Command Mode)
=============================================================
"""

HELP_TEXT = """
Available commands:
  ---------- Phase 1 (Active) ----------
  rotate_cw           Rotate 180 deg clockwise (rice bowl over curry)
  rotate_ccw          Rotate 180 deg counter-clockwise (return home)
  stop                Emergency stop - all relays OFF
  status              Show current relay states
  calibrate <sec>     Run CW motor for N seconds (for timing tuning)

  ---------- Phase 2 (Wire first, then enable) ----------
  bowl_down           Lower rice bowl
  bowl_up             Raise rice bowl
  mix <sec>           Run mixer for N seconds
  heat <sec>          Heat for N seconds

  ---------- General ----------
  help                Show this help
  exit / quit         Safe shutdown
"""


def cmd_status():
    """Show the current state of all relays."""
    state = rc.get_state()
    print("\nCurrent Relay States:")
    print("-" * 50)
    pin_names = {
        config.PIN_ROTATION_CW:    "CH1 - Rotation CW",
        config.PIN_ROTATION_CCW:   "CH2 - Rotation CCW",
        config.PIN_HYDRAULIC_DOWN: "CH3 - Hydraulic DOWN",
        config.PIN_HYDRAULIC_UP:   "CH4 - Hydraulic UP",
        config.PIN_MIXER:          "CH5 - Mixer",
        config.PIN_HEATER:         "CH6 - Heater",
        config.PIN_RICE_DISPENSER: "CH7 - Rice Dispenser",
        config.PIN_WATER_PUMP:     "CH8 - Water Pump",
    }
    for pin, label in pin_names.items():
        on = state.get(pin, False)
        marker = "[ON ]" if on else "[OFF]"
        print(f"  {marker}  GPIO {pin:2d}  {label}")
    print("-" * 50 + "\n")


def cmd_help():
    print(HELP_TEXT)


def parse_and_execute(line: str) -> bool:
    """
    Parse and run a single user command.
    Returns False if user wants to exit, True otherwise.
    """
    parts = line.strip().split()
    if not parts:
        return True

    cmd = parts[0].lower()
    args = parts[1:]

    try:
        if cmd in ("exit", "quit", "q"):
            return False

        elif cmd == "help":
            cmd_help()

        elif cmd == "status":
            cmd_status()

        elif cmd == "stop":
            rc.all_relays_off()
            print("All relays turned OFF.")

        elif cmd == "rotate_cw":
            print("Rotating 180 degrees clockwise...")
            rotation.rotate_cw()
            print("Done.")

        elif cmd == "rotate_ccw":
            print("Rotating 180 degrees counter-clockwise (return home)...")
            rotation.rotate_ccw()
            print("Done.")

        elif cmd == "calibrate":
            if not args:
                print("Usage: calibrate <seconds>  (e.g., calibrate 4.5)")
            else:
                duration = float(args[0])
                print(f"Calibrating: running CW for {duration}s...")
                rotation.calibrate_rotation_time(duration)
                print("Observe the angle and update ROTATION_TIME_180 in config.py.")

        elif cmd == "bowl_down":
            print("Lowering bowl...")
            hydraulic.bowl_down()
            print("Done.")

        elif cmd == "bowl_up":
            print("Raising bowl...")
            hydraulic.bowl_up()
            print("Done.")

        elif cmd == "mix":
            duration = float(args[0]) if args else config.DEFAULT_MIX_TIME
            print(f"Mixing for {duration}s...")
            mixer.mix_for_duration(duration)
            print("Done.")

        elif cmd == "heat":
            duration = float(args[0]) if args else config.DEFAULT_COOK_TIME
            print(f"Heating for {duration}s...")
            heater.cook_for_duration(duration)
            print("Done.")

        else:
            print(f"Unknown command: '{cmd}'. Type 'help' to see options.")

    except KeyboardInterrupt:
        print("\nInterrupted. Stopping all relays...")
        rc.all_relays_off()

    except Exception as e:
        logger.error(f"Error executing '{cmd}': {e}", exc_info=True)
        print(f"Error: {e}")
        # Safety: kill all relays on any unexpected error
        rc.all_relays_off()

    return True


def main():
    print(BANNER)
    logger.info("Biryani Maker control started")

    # Initialize hardware
    rc.init_relays()
    print(f"Initialized {len(rc.ALL_RELAY_PINS)} relays (all OFF).")
    print("Type 'help' for commands, 'exit' to quit.\n")

    # Main REPL loop
    try:
        while True:
            try:
                line = input("biryani> ")
            except EOFError:
                break
            if not parse_and_execute(line):
                break
    finally:
        print("\nShutting down safely...")
        rc.shutdown()
        logger.info("Biryani Maker control stopped")


if __name__ == "__main__":
    main()
