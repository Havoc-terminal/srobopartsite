# 4WD Autonomous Rover — Interactive Exploded View
(https://havoc-terminal.github.io/srobopartsite/)
Scroll-driven interactive hardware showcase for my 4WD autonomous robotic rover build. Scrolling down disassembles the full 96-frame 1080p sequence layer by layer, while scrolling up reassembles it.

## Hardware Stack

- **Compute:** Raspberry Pi 4 Model B
- **Motor Control:** SmartElex RLS06 motor driver board
- **Drivetrain:** 4× geared DC motors, brass axle couplers, 65mm rubber tires
- **Sensing & Vision:** HC-SR04 ultrasonic distance sensor, CP PLUS pan-tilt camera module
- **Chassis & Wiring:** Dual-deck black plates, hexagonal brass standoffs, M3 fasteners, solderless breadboard bus, jumper wire harnesses

## Run Locally

Start the local multi-threaded static server:

```bash
python serve.py
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

## Export MP4 Video (Optional)

Requires `numpy` and `ffmpeg` on `PATH`. To render eased 60 FPS and 120 FPS MP4 videos from `frames/`:

```bash
python render_rover_animation.py
```

## Project Structure

```text
.
├── index.html                   # Scroll-driven canvas viewer and subsystem breakdown
├── serve.py                     # Threaded local HTTP server
├── render_rover_animation.py    # FFmpeg + NumPy MP4 video exporter
└── frames/                      # 96 sequential 1920x1080 rover disassembly frames
```
