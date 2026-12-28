# RPi-IMU-DoorMonitor

<p align="center"><img src="assets/social_preview.png" alt="RPi-IMU-DoorMonitor banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/RPi-IMU-DoorMonitor/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/RPi-IMU-DoorMonitor/actions/workflows/ci.yml)
[![Platform: Raspberry Pi](https://img.shields.io/badge/Target-Raspberry%20Pi%20I2C-4ade80)](door_monitor.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Self-healing Raspberry Pi MPU6050 door / chiller-state monitor** designed for noisy jumper-wire environments and unattended `systemd` deployments.

## Features
- **Gravity Auto-Orientation:** Measures `ACCEL_X/Y/Z` at startup to pick the hinge axis and automatically flips sign when mounted upside down.
- **Anti-Slam `±2000°/s` Gyro Range** (`GYRO_CONFIG = 0x18`, `16.4 LSB/(°/s)`) prevents saturation during hard door slams.
- **200-Sample Zero-Offset Calibration** with `OSError` retry shielding against transient I2C bus glitches.
- **Deadband Clamp + Hysteresis + Auto-Heal:** Prevents drift spikes and recovers cleanly across power cycles via persisted `DOOR_STATE_FILE`.
- **Hardware-Free Unit Tests:** Pure `detect_hinge_axis()` and `update_door_state()` functions tested in CI without physical I2C hardware.

## Configuration (Environment Variables)
| Variable | Default | Purpose |
|---|---|---|
| `MPU6050_ADDR` | `0x68` | I2C device address (hex string; e.g., `0x69` if `AD0` is tied HIGH) |
| `DOOR_STATE_FILE` | `/var/lib/imu-door-monitor/door_state.txt` | Persistent `OPEN` / `CLOSED` state file |
| `DOOR_OPEN_ANGLE` | `60.0` | Angle threshold (deg) to trigger `OPENED` |
| `DOOR_CLOSE_WINDOW` | `20.0` | Return angle window (deg) to trigger `CLOSED` |
| `GYRO_DEADBAND` | `2.0` | Angular-rate noise floor (deg/s) ignored during integration |
| `LOOP_SPEED` | `0.02` | Target sample period in seconds (`50 Hz`) |

## Quick Start (Raspberry Pi)
```bash
sudo raspi-config nonint do_i2c 0
sudo apt install -y python3-smbus i2c-tools
i2cdetect -y 1   # confirm 0x68 appears

# Foreground test
DOOR_STATE_FILE=/tmp/door_state.txt python3 door_monitor.py
```

### Install as a `systemd` Service
```bash
sudo cp systemd/imu-door-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now imu-door-monitor
journalctl -u imu-door-monitor -f
```

## Running Tests
```bash
python -m unittest discover -s tests -v
```

## Author & License
Authored by **Muhammad Zeeshan** ([GitHub](https://github.com/m-zeeshanbaitussalam)) · [MIT License](LICENSE)
