# Smart Traffic AI

An AI-driven smart traffic intersection simulator with emergency priority using 4 individual video feeds.

## Features
- Process 4 separate live video feeds simultaneously using YOLOv8.
- Each video feed corresponds precisely to one intersection lane (Lane 1, 2, 3, 4).
- Adaptive traffic signal controller based on real-time vehicle counts per lane.
- Emergency vehicle priority override.
- Real-time simulation using Pygame synchronized with video detections.
- Merged Detection Dashboard displaying all 4 feeds in a 2x2 grid.

## Setup
```bash
pip install -r requirements.txt
```

Download `yolov8n.pt` and place it in the `models/` directory or it will be downloaded automatically by ultralytics.

Place your 4 test videos in the `data/` directory named exactly as follows:
- `data/lane1.mp4`
- `data/lane2.mp4`
- `data/lane3.mp4`
- `data/lane4.mp4`

*(If these files are missing, the system will fallback to `data/traffic_video.mp4` if available, or webcam `0` for any missing streams for testing purposes.)*

## Run
```bash
python main.py
```
