# Camera controller

This directory contains the Webots Python controller.

Required files:
- `camera_controller.py` — main controller: keyboard input, PID calls, camera capture, OpenCV display, and YOLOv8 inference.
- `pid_controller.py` — PID implementation imported by the main controller.

In Webots, set the Crazyflie robot's controller to `camera_controller`.

Keep both Python files in this same directory so this import works:

```python
from pid_controller import pid_velocity_fixed_height_controller
```

The main controller also needs the Python packages in the repository's `requirements.txt` and access to the Webots Python `controller` module.
