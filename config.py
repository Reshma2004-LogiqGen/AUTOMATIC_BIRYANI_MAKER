"""
config.py
=========
Central configuration file for the Automatic Biryani Maker.

Contains GPIO pin assignments, timing constants, and relay logic settings.
Edit values here to match your specific hardware setup.

Author: Logiq Gen
Project: Automatic Biryani Maker
"""

# =====================================================================
# RELAY LOGIC CONFIGURATION
# =====================================================================
# Most cheap 5V relay modules are ACTIVE LOW:
#   GPIO LOW (0V)  -> Relay ON
#   GPIO HIGH (3.3V) -> Relay OFF
#
# If your relay module is ACTIVE HIGH, set this to False.
# To verify: connect one relay channel, run a quick test - if relay
# clicks ON when you set GPIO HIGH, your module is ACTIVE HIGH.
# =====================================================================
RELAY_ACTIVE_LOW = True


# =====================================================================
# GPIO PIN MAPPING (BCM numbering)
# =====================================================================
# Phase 1 (Current) - Only rotation relays are active.
# Phase 2/3 pins are reserved here for future expansion.
# =====================================================================

# --- Phase 1: Rotation Motor (Motor 2) ---
PIN_ROTATION_CW = 17    # Relay CH1 -> AC Live -> White wire (CW rotation)
PIN_ROTATION_CCW = 27   # Relay CH2 -> AC Live -> Blue wire (CCW rotation)

# --- Phase 2: Hydraulic, Mixer, Heater ---
PIN_HYDRAULIC_DOWN = 22  # Relay CH3 -> Hydraulic solenoid for bowl DOWN
PIN_HYDRAULIC_UP = 23    # Relay CH4 -> Hydraulic solenoid for bowl UP
PIN_MIXER = 24           # Relay CH5 -> Mixing motor ON/OFF
PIN_HEATER = 25          # Relay CH6 -> Internal heater ON/OFF

# --- Phase 3: Auto Dispensers ---
PIN_RICE_DISPENSER = 5   # Relay CH7 -> Rice dispenser ON/OFF
PIN_WATER_PUMP = 6       # Relay CH8 -> Water pump/solenoid ON/OFF


# =====================================================================
# TIMING CONSTANTS (in seconds)
# =====================================================================
# CALIBRATE these values on your physical machine!
# Run calibration_helper.py to measure and update these.
# =====================================================================

# How long Motor 2 needs to be ON to rotate the assembly exactly 180 degrees.
# This depends on motor RPM, gearbox ratio, and mechanical load.
# Start with 4.5 and tune by trial.
ROTATION_TIME_180 = 4.5

# Safety delay between switching CW <-> CCW (motor must fully stop).
# DO NOT reduce below 0.5 - it can damage the motor and capacitor.
ROTATION_DIRECTION_SWITCH_DELAY = 1.0

# How long hydraulic stays activated for bowl up/down (Phase 2).
HYDRAULIC_DOWN_TIME = 5.0
HYDRAULIC_UP_TIME = 5.0

# Default mixing duration (seconds)
DEFAULT_MIX_TIME = 30.0

# Default heater cooking duration for rice (seconds)
DEFAULT_COOK_TIME = 900.0  # 15 minutes


# =====================================================================
# LOGGING CONFIGURATION
# =====================================================================
LOG_FILE = "logs/biryani_maker.log"
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


# =====================================================================
# SAFETY FLAGS
# =====================================================================
# When True, relay_controller will refuse to turn ON two interlocked
# relays simultaneously. NEVER disable this.
ENABLE_INTERLOCK = True

# Maximum continuous ON time for any relay (safety cutoff in seconds).
# Prevents runaway if code crashes mid-operation.
MAX_RELAY_ON_TIME = 30.0


# =====================================================================
# DEVELOPMENT MODE
# =====================================================================
# Set to True when running on a non-Pi machine (laptop) for testing.
# Uses a mock GPIO instead of real hardware.
# Set to False on Raspberry Pi.
SIMULATION_MODE = False
