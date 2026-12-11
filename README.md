# Driver Monitoring System with IoT

A laptop-based driver monitoring prototype using Python, OpenCV and MediaPipe.

## Phase 1
- Webcam capture
- Face landmark visualization
- Eye Aspect Ratio (EAR)
- Rolling PERCLOS estimate
- Continuous eye-closure warning
- CSV event logging
- Basic audible alert

## Requirements
- Python 3.11 recommended
- Laptop webcam
- macOS, Windows or Linux

## Setup (macOS / Linux)
```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python ai_engine/main.py
```

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python ai_engine/main.py
```

Press Q or Esc to exit.

## Configuration
Edit constants at the top of `ai_engine/main.py`:
- `CAMERA_INDEX`: usually 0; try 1 if needed.
- `EAR_THRESHOLD`: initial eye-closure threshold; calibrate for each camera/user.
- `DROWSY_SECONDS`: continuous eye-closure duration before warning.
- `PERCLOS_WINDOW_SECONDS`: rolling analysis window.
- `PERCLOS_WARNING_THRESHOLD`: fatigue warning threshold.

Events are saved to `logs/detection_events.csv`.

## Roadmap
1. AI vision: MAR, head pose, gaze and phone detection.
2. C++ alert engine and software IoT simulator.
3. FastAPI, MySQL and MQTT.
4. React monitoring dashboard.
5. Integration, tests and Docker.

## Safety
This is an academic prototype, not a certified driver-safety device. Results depend on camera placement,
lighting, glasses, facial geometry and frame rate. Do not use it as a substitute for safe driving.
