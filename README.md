# GoPro USB Streaming Linux Desktop App

A Linux desktop application to connect to a GoPro camera over USB, enable control, and stream live video.

## Features

- USB Ethernet Device Detection
- GoPro mDNS Discovery
- Open GoPro HTTP Control
- RTSP / UDP Live Streaming
- PyQt6 Modern UI

## Setup

1. Install GStreamer dependencies:
   ```bash
   sudo apt install gstreamer1.0-tools gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-libav
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app/main.py
   ```
