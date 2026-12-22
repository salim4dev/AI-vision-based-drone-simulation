
from controller import Robot, Keyboard
import numpy as np
import cv2
from math import cos, sin

from pid_controller import pid_velocity_fixed_height_controller
from ultralytics import YOLO

# --------------------------------------------------
# INITIALIZATION
# --------------------------------------------------

robot = Robot()
timestep = int(robot.getBasicTimeStep())

# Load YOLO model
print("Loading YOLO model...")
model = YOLO("yolov8n.pt")
print("YOLO model loaded!")

# --------------------------------------------------
# MOTORS
# --------------------------------------------------

m1_motor = robot.getDevice("m1_motor")
m2_motor = robot.getDevice("m2_motor")
m3_motor = robot.getDevice("m3_motor")
m4_motor = robot.getDevice("m4_motor")

for motor, direction in [
    (m1_motor, -1),
    (m2_motor, 1),
    (m3_motor, -1),
    (m4_motor, 1)
]:
    motor.setPosition(float('inf'))
    motor.setVelocity(direction)

# --------------------------------------------------
# SENSORS
# --------------------------------------------------

imu = robot.getDevice("inertial_unit")
gps = robot.getDevice("gps")
gyro = robot.getDevice("gyro")
camera = robot.getDevice("camera")

for sensor in [imu, gps, gyro, camera]:
    sensor.enable(timestep)

# --------------------------------------------------
# KEYBOARD
# --------------------------------------------------

keyboard = Keyboard()
keyboard.enable(timestep)

# --------------------------------------------------
# PID CONTROLLER
# --------------------------------------------------

PID_CF = pid_velocity_fixed_height_controller()

past_x_global = 0
past_y_global = 0
past_time = robot.getTime()

height_desired = 1.0

# Movement speeds
MOVE_SPEED = 1.0
ROTATION_SPEED = 1.0
ALTITUDE_SPEED = 0.5

print("Crazyflie Python controller started!")
print("Arrow keys: move")
print("W/S: altitude")
print("A/D: rotation")
print("Combine keys for diagonal movement.")

# --------------------------------------------------
# MAIN SIMULATION LOOP
# --------------------------------------------------

while robot.step(timestep) != -1:

    dt = robot.getTime() - past_time

    if dt <= 0:
        continue

    # ----------------------------------------------
    # READ SENSORS
    # ----------------------------------------------

    roll, pitch, yaw = imu.getRollPitchYaw()

    yaw_rate = gyro.getValues()[2]

    gps_values = gps.getValues()

    altitude = gps_values[2]
    x_global = gps_values[0]
    y_global = gps_values[1]

    vx_global = (x_global - past_x_global) / dt
    vy_global = (y_global - past_y_global) / dt

    # Convert velocity to body coordinates
    vx = vx_global * cos(yaw) + vy_global * sin(yaw)
    vy = -vx_global * sin(yaw) + vy_global * cos(yaw)

    # ----------------------------------------------
    # KEYBOARD CONTROL
    # ----------------------------------------------

    forward = 0
    sideways = 0
    yaw_desired = 0
    height_change = 0

    key = keyboard.getKey()

    while key > 0:

        if key == Keyboard.UP:
            forward = MOVE_SPEED

        elif key == Keyboard.DOWN:
            forward = -MOVE_SPEED

        elif key == Keyboard.RIGHT:
            sideways = -MOVE_SPEED

        elif key == Keyboard.LEFT:
            sideways = MOVE_SPEED

        elif key == ord('A'):
            yaw_desired = ROTATION_SPEED

        elif key == ord('D'):
            yaw_desired = -ROTATION_SPEED

        elif key == ord('W'):
            height_change = ALTITUDE_SPEED

        elif key == ord('S'):
            height_change = -ALTITUDE_SPEED

        key = keyboard.getKey()

    # Update desired altitude
    height_desired += height_change * dt

    # Keep altitude target within reasonable limits
    height_desired = max(0.15, min(height_desired, 3.0))

    # ----------------------------------------------
    # PID FLIGHT CONTROL
    # ----------------------------------------------

    motor_power = PID_CF.pid(
        dt,
        forward,
        sideways,
        yaw_desired,
        height_desired,
        roll,
        pitch,
        yaw_rate,
        altitude,
        vx,
        vy
    )

    # ----------------------------------------------
    # APPLY MOTOR SPEEDS
    # ----------------------------------------------

    m1_motor.setVelocity(-motor_power[0])
    m2_motor.setVelocity(motor_power[1])
    m3_motor.setVelocity(-motor_power[2])
    m4_motor.setVelocity(motor_power[3])

    # ----------------------------------------------
    # CAMERA AND YOLO DETECTION
    # ----------------------------------------------

    image = camera.getImage()

    if image is not None:

        width = camera.getWidth()
        height = camera.getHeight()

        frame = np.frombuffer(
            image,
            dtype=np.uint8
        ).reshape((height, width, 4))

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGRA2BGR
        )

        # Run YOLO detection
        results = model(frame, verbose=False)[0]

        for box in results.boxes:

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            label = model.names[class_id]

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            text = f"{label} {confidence:.2f}"

            cv2.putText(
                frame,
                text,
                (x1, max(y1 - 10, 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

        # Display altitude
        cv2.putText(
            frame,
            f"ALT: {altitude:.2f}m",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            1
        )

        cv2.imshow(
            "Crazyflie YOLOv8 Detection",
            frame
        )

        cv2.waitKey(1)

    # ----------------------------------------------
    # UPDATE PREVIOUS MEASUREMENTS
    # ----------------------------------------------

    past_time = robot.getTime()
    past_x_global = x_global
    past_y_global = y_global

# --------------------------------------------------
# CLEANUP
# --------------------------------------------------

cv2.destroyAllWindows()
