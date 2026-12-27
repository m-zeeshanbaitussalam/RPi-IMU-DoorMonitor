"""Raspberry Pi MPU6050 Door/Chiller State Monitor (systemd-ready, auto-orientation).

Author: Muhammad Zeeshan (https://github.com/m-zeeshanbaitussalam)
License: MIT
"""
import os
import time

PWR_MGMT_1 = 0x6B
GYRO_CONFIG = 0x1B
ACCEL_XOUT_H = 0x3B
ACCEL_YOUT_H = 0x3D
ACCEL_ZOUT_H = 0x3F
GYRO_XOUT_H = 0x43
GYRO_YOUT_H = 0x45
GYRO_ZOUT_H = 0x47

I2C_ADDRESS = int(os.environ.get("MPU6050_ADDR", "0x68"), 16)
STATE_FILE = os.environ.get("DOOR_STATE_FILE", "/var/lib/imu-door-monitor/door_state.txt")
OPEN_ANGLE = float(os.environ.get("DOOR_OPEN_ANGLE", "60.0"))
CLOSE_WINDOW = float(os.environ.get("DOOR_CLOSE_WINDOW", "20.0"))
DEADBAND = float(os.environ.get("GYRO_DEADBAND", "2.0"))
SCALE_FACTOR = 16.4  # +/- 2000 deg/sec mode
LOOP_SPEED = float(os.environ.get("LOOP_SPEED", "0.02"))


def read_raw_data(bus, addr, i2c_addr=I2C_ADDRESS):
    """Read signed 16-bit big-endian sensor register from I2C."""
    high = bus.read_byte_data(i2c_addr, addr)
    low = bus.read_byte_data(i2c_addr, addr + 1)
    val = (high << 8) | low
    return val - 65536 if val > 32768 else val


def detect_hinge_axis(accel_x: int, accel_y: int, accel_z: int):
    """Select the axis aligned with gravity and sign for upside-down mounting."""
    magnitudes = {"X": accel_x, "Y": accel_y, "Z": accel_z}
    axis = max(magnitudes, key=lambda k: abs(magnitudes[k]))
    direction = 1 if magnitudes[axis] > 0 else -1
    reg = {"X": GYRO_XOUT_H, "Y": GYRO_YOUT_H, "Z": GYRO_ZOUT_H}[axis]
    return axis, direction, reg


def update_door_state(current_state: str, current_angle: float, speed: float, dt: float,
                      open_angle: float = OPEN_ANGLE, close_window: float = CLOSE_WINDOW,
                      deadband: float = DEADBAND):
    """Pure step function: integrate gyro rate with deadband, hysteresis, and auto-heal."""
    if abs(speed) > deadband:
        current_angle += speed * dt

    event = None
    if current_state == "CLOSED":
        if current_angle >= open_angle:
            current_state = "OPEN"
            event = "OPENED"
        elif current_angle < -open_angle:
            current_angle = 0.0
            event = "AUTO_HEAL_CLOSED"
        elif abs(speed) <= deadband:
            current_angle = 0.0
    elif current_state == "OPEN":
        if current_angle <= close_window:
            current_state = "CLOSED"
            event = "CLOSED"
        elif current_angle > open_angle + 30.0:
            current_angle = open_angle
            event = "AUTO_HEAL_OPEN"
    return current_state, current_angle, event


def read_saved_state(path: str = STATE_FILE) -> str:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            val = f.read().strip().upper()
            if val in ("OPEN", "CLOSED"):
                return val
    return "CLOSED"


def save_state(state: str, path: str = STATE_FILE) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(state)


def main():
    import smbus  # Raspberry Pi I2C dependency

    bus = smbus.SMBus(1)
    try:
        bus.write_byte_data(I2C_ADDRESS, PWR_MGMT_1, 0)
        bus.write_byte_data(I2C_ADDRESS, GYRO_CONFIG, 0x18)  # 2000 deg/s anti-slam range
    except OSError as exc:
        raise SystemExit(f"CRITICAL: MPU6050 not found at {hex(I2C_ADDRESS)}: {exc}")

    print("Detecting orientation via gravity... keep door still.")
    time.sleep(1.0)
    axis, direction, target_reg = detect_hinge_axis(
        read_raw_data(bus, ACCEL_XOUT_H),
        read_raw_data(bus, ACCEL_YOUT_H),
        read_raw_data(bus, ACCEL_ZOUT_H),
    )
    print(f"[AUTO-CONFIG] Hinge axis: {axis} (dir={direction:+d})")

    print("Calibrating gyroscope (200 samples)...")
    offset = 0.0
    ok = 0
    while ok < 200:
        try:
            offset += read_raw_data(bus, target_reg) / SCALE_FACTOR
            ok += 1
        except OSError:
            pass
        time.sleep(0.01)
    offset /= 200.0

    current_angle = 0.0
    current_state = read_saved_state()
    last_time = time.time()
    print(f"Armed. Recovered state: {current_state}")

    try:
        while True:
            now = time.time()
            dt = now - last_time
            last_time = now
            try:
                raw_speed = (read_raw_data(bus, target_reg) / SCALE_FACTOR) - offset
            except OSError:
                time.sleep(0.01)
                continue

            speed = raw_speed * direction
            current_state, current_angle, event = update_door_state(
                current_state, current_angle, speed, dt
            )
            if event in ("OPENED", "CLOSED"):
                save_state(current_state)
                print(f"\n[EVENT] Door {event} (angle={current_angle:.1f} deg)")
            elif event:
                print(f"\n[AUTO-HEAL] {event}")
            time.sleep(LOOP_SPEED)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()
