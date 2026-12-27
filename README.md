# RPi-IMU-DoorMonitor

<p align="center"><img src="assets/social_preview.png" alt="RPi-IMU-DoorMonitor banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/RPi-IMU-DoorMonitor/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/RPi-IMU-DoorMonitor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Self-healing Raspberry Pi MPU6050 door / chiller-state monitor** designed for noisy jumper-wire environments and unattended `systemd` deployments.

## Features
- **Universal Gravity Auto-Orientation:** Detects which axis (`X/Y/Z`) aligns with gravity and flips sign automatically if mounted upside down.
- **Anti-Slam `2000°/s` Gyro Range** (`GYRO_CONFIG = 0x18`) prevents clipping on hard door slams.
- **200-Sample Zero-Offset Calibration** with `OSError` retry shield against transient I2C bus glitches.
- **Deadband Clamp + Hysteresis + Auto-Heal** recovers gracefully from power outages using persisted state (`DOOR_STATE_FILE`).
- **Hardware-Free Unit Tests** via pure `update_door_state()` step function.

## Quick Start (Raspberry Pi)
```bash
sudo apt install python3-smbus i2c-tools
DOOR_STATE_FILE=/var/lib/imu-door-monitor/door_state.txt python3 door_monitor.py
```
For boot persistence, copy [systemd/imu-door-monitor.service](systemd/imu-door-monitor.service) to `/etc/systemd/system/`.

## Running Tests
```bash
python -m unittest discover -s tests -v
```

## Author & License
Authored by **Muhammad Zeeshan** · [MIT License](LICENSE)
