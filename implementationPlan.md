# GoPro USB Streaming Linux Desktop App — Implementation Plan

## Project Goal

Develop a Linux desktop application that:

* Connects to a GoPro camera over USB
* Enables Open GoPro wired control
* Starts and receives the live video stream
* Displays low-latency video in a desktop UI
* Maintains connection stability
* Provides extensible camera controls

The system should support modern GoPro cameras exposing the Open GoPro HTTP API over USB Ethernet/NCM.

---

# 1. System Architecture

## High-Level Architecture

```text
┌────────────────────────────┐
│ Linux Desktop Application  │
├────────────────────────────┤
│ UI Layer (PyQt6)           │
├────────────────────────────┤
│ Stream Renderer            │
│ - OpenCV OR GStreamer      │
├────────────────────────────┤
│ Camera Controller          │
│ - HTTP API Client          │
│ - Keep Alive Manager       │
│ - Preset Control           │
├────────────────────────────┤
│ Device Discovery           │
│ - USB Ethernet Detection   │
│ - mDNS/IP Resolution       │
├────────────────────────────┤
│ GoPro Camera               │
│ USB-C → NCM Ethernet       │
│ RTSP / UDP Stream          │
└────────────────────────────┘
```

---

# 2. Recommended Tech Stack

## Language

### Python 3.12+

Reasons:

* Fastest development
* Excellent multimedia ecosystem
* Easy RTSP integration
* Strong Linux compatibility
* Excellent async/networking support

---

## UI Framework

### Preferred: PyQt6

Advantages:

* Stable
* Native Linux support
* Good threading model
* Video rendering integration
* Packaging support

Alternative:

* GTK4/libadwaita

---

## Video Stack

### Preferred: GStreamer

Reason:

* Native RTSP handling
* Hardware acceleration
* Lower latency
* Stable streaming
* Better than OpenCV for production

Required packages:

```bash
sudo apt install \
    gstreamer1.0-tools \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-libav
```

Python bindings:

```bash
pip install pygobject
```

---

## HTTP Client

### httpx

Reasons:

* Async support
* Better timeout handling
* Modern API

Install:

```bash
pip install httpx
```

---

## mDNS Discovery

### zeroconf

Install:

```bash
pip install zeroconf
```

---

## Logging

### structlog

Install:

```bash
pip install structlog
```

---

# 3. Project Structure

```text
gopro-streamer/
│
├── app/
│   ├── main.py
│   │
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── video_widget.py
│   │   ├── controls_panel.py
│   │   └── status_bar.py
│   │
│   ├── camera/
│   │   ├── discovery.py
│   │   ├── client.py
│   │   ├── keep_alive.py
│   │   ├── webcam.py
│   │   ├── preview.py
│   │   └── presets.py
│   │
│   ├── streaming/
│   │   ├── gst_player.py
│   │   ├── rtsp.py
│   │   └── udp.py
│   │
│   ├── services/
│   │   ├── connection_manager.py
│   │   └── state_manager.py
│   │
│   ├── models/
│   │   ├── camera_info.py
│   │   └── camera_state.py
│   │
│   └── utils/
│       ├── logging.py
│       ├── networking.py
│       └── constants.py
│
├── tests/
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

# 4. Functional Requirements

## Core Features

### FR-1 Device Detection

The system shall detect GoPro cameras connected via USB Ethernet/NCM.

---

### FR-2 Camera Discovery

The system shall identify the GoPro IP address through:

* mDNS discovery
* IP derivation from serial
* Network scan fallback

---

### FR-3 Wired USB Control

The system shall enable wired USB control using:

```http
GET /gopro/camera/control/wired_usb?p=1
```

---

### FR-4 Keep Alive

The system shall send keep_alive requests every 3 seconds.

---

### FR-5 Stream Reception

The system shall receive:

* RTSP webcam stream
  OR
* UDP preview stream

---

### FR-6 Video Rendering

The system shall render the stream in real-time inside the UI.

---

### FR-7 Connection Recovery

The system shall automatically reconnect after:

* USB disconnect
* Camera reboot
* Stream interruption

---

### FR-8 Camera Information

The system shall retrieve:

* Model
* Firmware
* Serial number
* Presets

---

### FR-9 Preset Management

The system shall allow changing presets.

---

# 5. Non-Functional Requirements

## Performance

### NFR-1 Latency

Target latency:

* ≤300ms RTSP
* ≤150ms UDP preview

---

### NFR-2 CPU Usage

Idle CPU:

* <5%

Streaming:

* <25% on mid-range CPU

---

### NFR-3 Recovery Time

Reconnect after disconnect:

* <5 seconds

---

# 6. Development Phases

# PHASE 1 — Basic Connectivity

## Goal

Establish communication with the camera.

---

## Tasks

### 1. USB Detection

Implementation:

* Detect `usb0`, `enx*`
* Verify GoPro subnet

Linux commands:

```bash
ip addr
nmcli device
```

Python:

* `psutil`
* `netifaces`

---

### 2. IP Resolution

Methods:

1. mDNS `_gopro-web`
2. Derive from serial
3. Network scan

---

### 3. HTTP Client

Implement:

* GET requests
* Timeouts
* Retries

Endpoints:

* `/gopro/camera/info`
* `/gopro/camera/get_date_time`

---

### Deliverable

CLI script:

```bash
python detect_camera.py
```

Output:

```text
Camera Found
Model: Hero12 Black
IP: 172.x.x.x
Firmware: ...
```

---

# PHASE 2 — Wired USB Control

## Goal

Enable stable camera control.

---

## Tasks

### 1. Enable Wired USB

Endpoint:

```http
GET /gopro/camera/control/wired_usb?p=1
```

---

### 2. Keep Alive Service

Thread/async loop:

```python
while connected:
    send_keep_alive()
    sleep(3)
```

Endpoint:

```http
GET /gopro/camera/keep_alive
```

---

### Deliverable

Stable persistent camera connection.

---

# PHASE 3 — Stream Reception

## Goal

Receive live video.

---

# OPTION A — RTSP Webcam (Recommended MVP)

## Advantages

* Easier
* More stable
* Standard protocol

---

## Tasks

### 1. Start Webcam Mode

Implement webcam start endpoint from OpenAPI.

---

### 2. Connect RTSP Stream

URL:

```text
rtsp://CAMERA_IP:554/live
```

---

### 3. GStreamer Pipeline

Example:

```bash
gst-launch-1.0 \
rtspsrc location=rtsp://172.x.x.x:554/live latency=0 \
! decodebin \
! autovideosink
```

---

### Deliverable

Standalone stream viewer.

---

# OPTION B — UDP Preview Stream

## Advantages

* Lower latency
* Better real-time preview

## Disadvantages

* More complex
* Manual decoding

---

## Pipeline

```bash
udpsrc port=8554
```

---

# PHASE 4 — Desktop UI

## Goal

Create usable application.

---

## UI Components

### Main Window

Contains:

* Video area
* Controls
* Status indicators

---

### Status Bar

Displays:

* Connected/disconnected
* FPS
* Latency
* Camera model

---

### Controls

Buttons:

* Connect
* Disconnect
* Start stream
* Stop stream
* Change preset

---

### Video Widget

Embed GStreamer sink.

---

# PHASE 5 — Stability & Recovery

## Goal

Production-level reliability.

---

## Tasks

### Automatic Reconnect

Detect:

* USB disconnect
* Stream timeout

Reconnect automatically.

---

### Stream Health Monitoring

Metrics:

* FPS
* Packet loss
* Freeze detection

---

### Exception Handling

Handle:

* Camera sleep
* USB reset
* RTSP disconnect

---

# 7. Important Technical Considerations

# A. GoPro Is NOT a USB Webcam

Critical:

The camera does NOT expose:

* `/dev/video0`

Instead:

* USB Ethernet
* HTTP API
* RTSP/UDP streaming

---

# B. Keep Alive Is Mandatory

Without keep_alive:

* camera sleeps
* stream dies

Send every:

* 3 seconds

---

# C. Webcam vs Preview

## Webcam

* More stable
* Slightly higher latency
* Standard RTSP

## Preview

* Lower latency
* Harder implementation

Recommendation:

* Build webcam first
* Add preview later

---

# D. H264/H265

Preview stream:

* Hero 12 and older → H264
* Hero 13+ → HEVC/H265

Need codec support.

---

# 8. Suggested Internal APIs

## CameraClient

```python
class CameraClient:
    async def connect(self)
    async def enable_usb_control(self)
    async def keep_alive(self)
    async def get_info(self)
    async def load_preset(self, preset_id)
```

---

## StreamManager

```python
class StreamManager:
    def start_rtsp(self)
    def stop_rtsp(self)
    def restart(self)
```

---

## DiscoveryService

```python
class DiscoveryService:
    def find_camera(self)
```

---

# 9. Packaging

## Development

```bash
python main.py
```

---

## Production

### Preferred

PyInstaller:

```bash
pyinstaller --onefile
```

---

## AppImage

Best Linux distribution method.

---

# 10. Testing Strategy

# Unit Tests

Mock:

* HTTP responses
* Discovery
* Stream startup

---

# Integration Tests

Test:

* Real GoPro
* USB reconnect
* Stream interruptions

---

# Stress Tests

Run:

* 4+ hour stream

Verify:

* memory leaks
* reconnect stability

---

# 11. Future Extensions

## Advanced Features

### Multi-camera support

---

### Recording

Save RTSP stream locally.

---

### OBS Integration

Virtual webcam output.

---

### AI Features

* Object detection
* Motion tracking
* Auto framing

---

### Web UI

Expose stream via browser.

---

# 12. Recommended MVP Scope

## MUST HAVE

* USB detection
* Camera info
* Wired USB control
* Keep alive
* RTSP stream
* Video rendering
* Basic UI

---

## SHOULD HAVE

* Auto reconnect
* Preset switching
* Stream stats

---

## NICE TO HAVE

* UDP preview
* Recording
* Multi-camera
* Virtual webcam

---

# 13. Estimated Timeline

## Solo Developer

| Phase              | Time     |
| ------------------ | -------- |
| Connectivity       | 1–2 days |
| USB control        | 1 day    |
| RTSP streaming     | 2–4 days |
| UI integration     | 3–5 days |
| Stability/recovery | 3–7 days |
| Packaging          | 1–2 days |

Total MVP:

* ~2–3 weeks part-time
* ~1 week full-time experienced dev

---

# 14. Recommended Initial Milestone

Build THIS first:

```text
1. Detect camera
2. Query /camera/info
3. Enable wired_usb
4. Open RTSP stream in GStreamer
5. Display video in PyQt window
```

If this works:

* the entire project is viable.
