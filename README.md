# Automatic Biryani Maker — Setup & Usage Guide

**Logiq Gen** | Raspberry Pi-based hardware automation project
**Phase 1**: Manual command-based control (rotation + interlock safety)

This README is your full step-by-step guide. Follow it in order — do **not** skip steps, especially the safety/wiring sections.

---

## Table of Contents

1. What this project does
2. Folder structure
3. Hardware checklist
4. Wiring diagram (Pi → Relay → Motor)
5. Raspberry Pi initial setup
6. Installing the project on Pi
7. Verifying relays (NO AC mains yet)
8. Connecting AC mains to the rotation motor
9. Running the control program
10. Calibrating 180° rotation
11. Troubleshooting
12. Future phases (hydraulic, heater, mixer, full auto)

---

## 1. What this project does (Phase 1)

In Phase 1, the Pi controls **only the rotation motor (Motor 2)** through a **2-channel relay module**. You'll be able to:
- Run `python3 main.py` on Pi terminal
- Type `rotate_cw` → machine rotates 180° clockwise (rice bowl ends above curry bowl)
- Type `rotate_ccw` → machine returns 180° to home position
- Type `stop` → emergency cuts all relays
- Type `status` → shows which relays are ON/OFF

Everything else (hydraulic up/down, heater, mixing) stays **manual** for Phase 1. The code is already scaffolded for Phase 2/3 — you just need to wire those components later.

---

## 2. Folder structure

```
biryani_maker/
├── README.md                  ← THIS FILE
├── requirements.txt           ← Python dependencies
├── config.py                  ← GPIO pins, timings, safety flags (EDIT THIS)
├── logger.py                  ← Logging setup
├── gpio_wrapper.py            ← GPIO abstraction (real Pi or mock)
├── relay_controller.py        ← Core relay ON/OFF + interlock safety
├── rotation.py                ← Motor 2 CW/CCW rotation
├── hydraulic.py               ← Bowl up/down (Phase 2)
├── mixer.py                   ← Mixing motor (Phase 2)
├── heater.py                  ← Internal heater (Phase 2)
├── recipes.py                 ← Full cook sequences (Phase 2/3)
├── main.py                    ← CLI entry point — RUN THIS
├── tests/
│   ├── test_relays.py         ← Relay click test (run first, no AC)
│   └── test_rotation.py       ← Rotation logic test (no AC)
└── logs/
    └── biryani_maker.log      ← Auto-created on first run
```

---

## 3. Hardware checklist

Before starting, make sure you have:

- [x] Raspberry Pi 4B (or 3B+) with power supply (5V / 3A)
- [x] 32 GB microSD card with Raspberry Pi OS installed
- [x] **2-channel** OR **8-channel** 5V relay module (8-ch recommended for future phases)
- [x] Single Phase AC Motor with gearbox (your blue motor with Red/White/Blue wires)
- [x] Run capacitor (per motor's spec — usually 4-6 µF / 450 V)
- [x] Female-to-female jumper wires (at least 10)
- [x] AC-rated wires for mains connections (1.5 mm² minimum)
- [x] Multimeter (for continuity testing) — **mandatory for safety**
- [x] RCCB / ELCB on AC mains line — **strongly recommended**
- [x] Insulating electrical tape, screwdrivers, wire strippers

---

## 4. Wiring diagram

### 4.1 Pi → Relay module (low-voltage, safe)

| Pi GPIO (BCM) | Pi Physical Pin | Relay Module | Purpose |
|---|---|---|---|
| 5V              | Pin 2  | VCC         | Power to relay module |
| GND             | Pin 6  | GND         | Common ground |
| GPIO 17         | Pin 11 | IN1         | CH1 → CW rotation |
| GPIO 27         | Pin 13 | IN2         | CH2 → CCW rotation |
| GPIO 22         | Pin 15 | IN3         | (Phase 2) Hydraulic DOWN |
| GPIO 23         | Pin 16 | IN4         | (Phase 2) Hydraulic UP |
| GPIO 24         | Pin 18 | IN5         | (Phase 2) Mixer |
| GPIO 25         | Pin 22 | IN6         | (Phase 2) Heater |
| GPIO 5          | Pin 29 | IN7         | (Phase 3) Rice dispenser |
| GPIO 6          | Pin 31 | IN8         | (Phase 3) Water pump |

### 4.2 Relay → AC Motor (HIGH VOLTAGE — be careful!)

⚠️ **DISCONNECT AC MAINS before doing this wiring. Verify with multimeter that there is no live voltage.**

Your motor has 3 wires (per the wiring label on the motor):
- **Red** = AC reference / Live tap
- **White** = Common (M)
- **Blue** = Capacitor side

Wiring plan:
```
                    AC MAINS LIVE (L)
                         │
                ┌────────┴────────┐
                │                 │
              CH1 COM          CH2 COM
              CH1 NO           CH2 NO
                │                 │
                ▼                 ▼
            WHITE wire         BLUE wire
                │                 │
                └──── RUN CAP ────┘
                  (4-6 µF / 450V)
                         │
                  AC MAINS NEUTRAL (N)  →  Motor neutral
```

**Step-by-step AC wiring:**
1. Connect **AC Live (L)** from mains → both **CH1 COM** and **CH2 COM** of the relay module
2. Connect **CH1 NO** (Normally Open) → motor's **White wire**
3. Connect **CH2 NO** (Normally Open) → motor's **Blue wire**
4. Wire the **run capacitor** between the **White** and **Blue** wires (per motor's wiring label)
5. Connect **AC Neutral (N)** → motor's neutral terminal
6. Connect motor's **earth/ground** → mains earth wire (safety)

**What this does:**
- CH1 ON → Live flows through White wire → motor rotates **CW** (machine 0° → 180°)
- CH2 ON → Live flows through Blue wire → motor rotates **CCW** (machine 180° → 0°)

---

## 5. Raspberry Pi initial setup

If your Pi is fresh, do these once:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip if not already there
sudo apt install -y python3 python3-pip python3-venv

# Verify Python version (need 3.7+)
python3 --version
```

---

## 6. Installing the project on Pi

### 6.1 Copy the project to Pi

Transfer this `biryani_maker/` folder to your Pi (via USB drive, `scp`, or download). For example:

```bash
# If you have the zip file on a USB:
cd ~/Desktop
unzip biryani_maker.zip
cd biryani_maker
```

### 6.2 Install Python dependencies

```bash
cd ~/Desktop/biryani_maker
pip3 install -r requirements.txt
```

This installs `RPi.GPIO`. If pip refuses with "externally-managed-environment", use:
```bash
pip3 install -r requirements.txt --break-system-packages
```

### 6.3 Verify config.py settings

Open `config.py` and check:
```python
SIMULATION_MODE = False         # Must be False on Pi
RELAY_ACTIVE_LOW = True         # Most cheap relays - leave True for now
ROTATION_TIME_180 = 4.5         # Will tune in Step 10
```

---

## 7. Verifying relays (NO AC mains yet)

⚠️ **Do NOT connect AC mains yet. We're only testing the relay module switching first.**

```bash
cd ~/Desktop/biryani_maker
python3 tests/test_relays.py
```

**Expected behavior:**
- Each of the 8 relay channels clicks ON, waits 2 seconds, clicks OFF
- You'll hear a clear "click-clack" sound from each relay
- The interlock test at the end should print "PASS: Interlock blocked it"

**Troubleshooting:**

| Problem | Fix |
|---|---|
| No clicks at all | Check VCC/GND wiring to relay module; relay LED should glow |
| Click happens when you set GPIO HIGH instead of LOW | Set `RELAY_ACTIVE_LOW = False` in `config.py` |
| Some channels click, others don't | Check that GPIO pin → IN pin jumper is firmly seated |
| `ImportError: No module named RPi.GPIO` | Run `pip3 install RPi.GPIO --break-system-packages` |

### 7.1 Multimeter continuity check (CRITICAL before AC)

Set your multimeter to **continuity mode** (beep mode):
1. Probe between **CH1 COM** and **CH1 NO**
2. Run `python3 tests/test_rotation.py` — should beep when CW relay is ON
3. Repeat for CH2 COM ↔ CH2 NO during CCW phase

If both pass → it's safe to connect AC.

---

## 8. Connecting AC mains to the rotation motor

⚠️ **Final safety checklist before flipping the AC switch:**
- [ ] All AC wires are insulated, no copper exposed
- [ ] Motor's earth wire is connected to mains earth
- [ ] RCCB / ELCB is installed on the AC line
- [ ] Capacitor is securely wired between White and Blue wires
- [ ] Pi and relay module are physically separated from AC live wires
- [ ] You are wearing dry shoes and not standing on wet ground
- [ ] No one is in the rotation path of the machine

If everything checks out, turn ON the AC mains breaker.

---

## 9. Running the control program

```bash
cd ~/Desktop/biryani_maker
python3 main.py
```

You'll see:
```
=============================================================
   AUTOMATIC BIRYANI MAKER - Control Console
   Logiq Gen | Phase 1 (Manual Command Mode)
=============================================================

Initialized 8 relays (all OFF).
Type 'help' for commands, 'exit' to quit.

biryani>
```

### 9.1 Phase 1 workflow

Run these commands one at a time:

```
biryani> status                    # Check all relays are OFF

biryani> rotate_cw                 # Rotates 180° CW (rice over curry)
                                   # Wait for it to complete

biryani> status                    # Confirm all OFF again

biryani> rotate_ccw                # Returns 180° CCW (home)

biryani> stop                      # Emergency stop everything

biryani> exit                      # Safe shutdown
```

### 9.2 Full manual workflow (current phase)

1. Run `python3 main.py`
2. **Manually** lower the rice bowl using your hydraulic
3. **Manually** pour rice + water + chicken marination
4. **Manually** switch ON the heater; let rice cook
5. **Manually** activate mixing motor to mix marination
6. Type `rotate_cw` in the terminal → machine rotates 180°, rice pours over curry
7. Wait a few seconds for rice to drop
8. Type `rotate_ccw` → machine returns to home
9. Type `exit`

---

## 10. Calibrating 180° rotation

Since Phase 1 has no encoder, we use **timing** to control how far the motor rotates. You need to find the exact number of seconds for a 180° rotation under your machine's actual load.

### 10.1 Calibration procedure

1. Mark the starting position of the assembly with a piece of tape
2. Run:
   ```
   biryani> calibrate 4.5
   ```
3. Observe: did the machine rotate **exactly** 180°, less, or more?
4. Adjust the value:
   - Rotated **less than 180°** → try `calibrate 5.0`
   - Rotated **more than 180°** → try `calibrate 4.0`
5. Repeat until you find the value that gives an exact 180° rotation
6. Open `config.py` and set `ROTATION_TIME_180` to that value
7. Save the file. Future `rotate_cw` and `rotate_ccw` will use this value automatically.

### 10.2 Recalibrate when:
- The mechanical load changes (e.g., heavier rice bowl)
- You replace the motor or capacitor
- Belt/gearbox wear changes the rotation speed

---

## 11. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Relay clicks but motor doesn't move | AC live not reaching motor | Verify L wire from mains → CH1 COM and CH2 COM |
| Motor rotates only one direction | Capacitor wiring wrong, OR one relay channel dead | Swap capacitor leads, or test both relays with multimeter |
| Motor stalls / hums but doesn't spin | Capacitor faulty, or wrong rating | Replace capacitor with correct µF value (per motor label) |
| Both relays trigger together | `INTERLOCK_PAIRS` mistakenly disabled | Re-enable `ENABLE_INTERLOCK = True` in `config.py` |
| `Permission denied` on GPIO | User not in `gpio` group | `sudo usermod -aG gpio $USER` then logout/login |
| Pi reboots when motor starts | Power supply too weak | Use a 5V/3A PSU; relay module noise back-feeding Pi |
| Logs not appearing | `logs/` folder permissions | `chmod 755 logs/` |
| Want to test on laptop (no Pi) | Test the logic without hardware | Set `SIMULATION_MODE = True` in `config.py` |

### 11.1 Reading logs

All actions are logged to `logs/biryani_maker.log`:
```bash
tail -f logs/biryani_maker.log
```
Useful for debugging what relays did what and when.

---

## 12. Future phases

When you're ready to expand:

### Phase 2 — Add hydraulic, mixer, heater to relay control
1. Wire hydraulic solenoids to CH3 (DOWN) and CH4 (UP)
2. Wire mixing motor to CH5
3. Wire heater to CH6 — **make sure the relay can handle the heater current**
4. Run the existing commands: `bowl_down`, `bowl_up`, `mix 30`, `heat 600`

### Phase 3 — Auto dispensers
1. Add rice auger to CH7 and water solenoid valve to CH8
2. Add a flow sensor to measure water dispensed accurately
3. Update `recipes.py → cook_chicken_biryani()` to remove the manual `input()` step

### Phase 4 — Smart features
- Add limit switches on hydraulic for accurate end-stop
- Add DS18B20 temperature sensor on heater for closed-loop cooking
- Add a physical START button on a GPIO input
- Build a Flask web UI / mobile app
- Integrate Logiq Gen's LLM for voice-controlled recipe selection

The code structure already supports all this — you just add the wiring and uncomment/extend the relevant module.

---

## License & Credits

Project: **Automatic Biryani Maker**
Company: **Logiq Gen**
Author: CTO & Co-Founder, Logiq Gen
Phase: 1 of 4 (Manual command-based control)
Date: May 2026

For questions or to expand into Phase 2+, reach out to the engineering team.

---

**Stay safe. Always disconnect AC before rewiring. When in doubt, check with a multimeter.**
