# AI-vision-based-drone-simulation

A simulated Crazyflie drone platform built with **Webots**, **Python**, **OpenCV**, and **YOLOv8**.

The project combines keyboard-based flight control, PID stabilization, a live onboard camera feed, and real-time object detection in a Webots environment. The current implementation is a simulation project; it does not require a physical Drone or external camera hardware.

> **Project status:** Working prototype. Flight control, camera streaming, and YOLOv8 inference have been tested in Webots. Detection quality depends on the simulated scene, camera view, lighting, and the pretrained model.

## Demo

![YOLO Drone Vision demo](media/demo.gif)


## Features

- Crazyflie quadcopter simulation in Webots.
- Python flight controller with PID-based stabilization.
- Keyboard flight commands:
  - Arrow keys: forward, backward, and lateral movement.
  - `W` / `S`: increase or decrease target altitude.
  - `A` / `D`: rotate left or right.
- Live camera stream from the simulated drone.
- OpenCV image processing and display.
- YOLOv8 object detection with bounding boxes, class labels, and confidence scores.
- Runs as a Webots simulation; no physical drone hardware is required.

## Architecture

```text
                         Webots world
                              |
                         Crazyflie robot
                              |
                 +------------+------------+
                 |                         |
          Python flight controller     Onboard camera
                 |                         |
          Keyboard input                 Image frame
                 |                         |
          PID controller                 OpenCV
                 |                         |
          Motor commands                 YOLOv8
                 |                         |
          Drone movement              Detections
                 |                         |
                 +------------+------------+
                              |
                      Live visual output
```




## Requirements

Before installing and running the simulation, make sure the following software and dependencies are available.

### Software

| Requirement | Description |
| :--- | :--- |
| **Operating system** | Windows, Linux, or macOS |
| **Webots** | R2027a (version used for development and testing) |
| **Python** | Python 3.13 (tested) |
| **Git** | Required to clone the repository |

### Python dependencies

The project uses the following Python libraries:

- **NumPy** – numerical operations.
- **OpenCV** – camera image processing and display.
- **Ultralytics** – YOLOv8 object detection.
- **PyTorch** – deep-learning backend used by YOLOv8.

Install these dependencies using the provided `requirements.txt` file:

```bash
pip install -r requirements.txt
```

### YOLOv8 model

The project uses the pretrained **YOLOv8 Nano model (`yolov8n.pt`)**.

The model weights are not included in the repository. They must be downloaded separately before starting the simulation. See the installation instructions below.

### Webots Python API

The Python `controller` module is provided by Webots. It is required by the drone controller and does not need to be installed separately through `pip`.

> **Note:** Webots must be installed locally, and its Python interpreter must be configured to use the project's Python environment.


## Installation

Follow these steps to set up and run the simulation.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-vision-based-drone-simulation.git
cd ai-vision-based-drone-simulation
```

### 2. Create and activate a Python environment

```bash
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Download the YOLOv8 model

Download the pretrained YOLOv8 Nano weights before launching the simulation:

```bash
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt'); print('YOLOv8 model ready.')"
```

This downloads the model to the Ultralytics cache. The controller can then load it using `YOLO("yolov8n.pt")`.

### 5. Configure Webots

1. Open Webots.
2. Go to **Tools → Preferences → Python command**.
3. Set the Python command to the interpreter inside the project's virtual environment:
   - **Windows:** `.venv\Scripts\python.exe`
   - **Linux / macOS:** `.venv/bin/python`
4. Save the preferences.

### 6. Launch the simulation

1. Open `worlds/crazyflie_break_room.wbt` in Webots.
2. Make sure the Crazyflie robot uses the `camera_controller` controller.
3. Start the simulation using the **Run** button.

The Crazyflie should start with keyboard control, camera streaming, and YOLOv8 object detection.

## Result

![Simulation](media/screenshots/simulation.png) 
![Detection ](media/screenshots/yolo-detection.png) |

## Controls

| Key | Action |
|---|---|
| `↑` | Move forward |
| `↓` | Move backward |
| `←` | Move left |
| `→` | Move right |
| `W` | Increase target altitude |
| `S` | Decrease target altitude |
| `A` | Rotate left |
| `D` | Rotate right |

Movement commands can be combined where supported by the controller. Keep the simulation at a safe altitude and test changes carefully.

See [`docs/controls.md`](docs/controls.md) for the control reference.

## Configuration notes

- The controller imports `pid_controller.py` from the same controller directory.
- The Webots robot's device names must match those used by the controller (motors, IMU, GPS, gyroscope, and camera).
- The current YOLO implementation uses the pretrained YOLOv8 nano model (`yolov8n.pt`).
- Inference on every camera frame can reduce simulation speed. Detection frequency and image resolution can be tuned later if performance becomes an issue.

## Known limitations

- This is a simulation, not a flight-ready controller for a real drone.
- Object detection accuracy is not guaranteed, especially for small, occluded, unusual, or poorly lit objects.
- Simulated textures, lighting, camera parameters, and object models can differ from real-world conditions.
- The current keyboard controller is a prototype and may need further tuning for smoother movement and more robust control.
- The project has not been validated for real-world flight.


