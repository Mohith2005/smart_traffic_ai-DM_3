import cv2
import numpy as np
import time
from ultralytics import YOLO
from src.vehicle_counter import VehicleCounter
from src.signal_controller import SignalController

# ── YOLO class IDs (COCO) that are vehicles ──────────────────────────────────
VEHICLE_CLASS_IDS = {2, 3, 5, 7}          # car, motorcycle, bus, truck

# Emergency‑vehicle class names.
# Standard YOLOv8n (COCO) does NOT include ambulance/fire‑truck/police.
# If you swap in a custom model that recognises these names, detection
# will work automatically.  We match on sub‑strings so partial names
# still trigger priority (e.g. "police car", "ambulance_front" etc.)
EMERGENCY_KEYWORDS = {'ambulance', 'fire_truck', 'firetruck',
                      'police', 'police_vehicle', 'police car',
                      'fire truck', 'rescue'}


def draw_emergency_banner(frame, lane_num):
    """Draw a vivid flashing red banner on a lane frame."""
    h, w = frame.shape[:2]
    # Transparent red overlay
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 70), (0, 0, 200), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    cv2.putText(frame, "EMERGENCY VEHICLE DETECTED!", (10, 28),
                cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"Lane {lane_num} – PRIORITY SIGNAL ACTIVATED",
                (10, 58), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 255), 2)
    return frame


def run_detection(video_sources, shared_data):
    """
    Reads 4 video streams in parallel, runs YOLO, counts vehicles per lane,
    detects emergency vehicles and updates shared_data for the Pygame simulation.

    Key fields written to shared_data:
      lane_counts      {1..4: int}
      signal_states    {1..4: "GREEN"|"YELLOW"|"RED"}
      emergency_active bool
      emergency_lane   int | None   – which lane triggered priority
      fps              float
    """
    model = YOLO('models/yolov8n.pt')

    # Build unique‑source → VideoCapture map to avoid opening same device twice
    unique_sources = list(dict.fromkeys(video_sources))   # preserves insertion order
    cap_dict = {src: cv2.VideoCapture(src) for src in unique_sources}

    counter = VehicleCounter()
    controller = SignalController(base_time=5.0, time_per_vehicle=1.0,
                                  yellow_time=2.0)

    # ── Test‑mode: press E in the OpenCV window to inject an emergency ───────
    test_emergency_lane = None   # None = off
    test_emergency_frames = 0

    def read_frames():
        source_frames = {}
        for src, cap in cap_dict.items():
            ret, frame = cap.read()
            if not ret and isinstance(src, str) and src != "0":
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = cap.read()
            source_frames[src] = frame if ret else None
        return [source_frames[src] for src in video_sources]

    while True:
        t0 = time.time()
        frames = read_frames()

        if all(f is None for f in frames):
            break

        counter.reset()
        display_frames = []

        # ── Process each lane's frame ─────────────────────────────────────
        for i, frame in enumerate(frames):
            lane_num = i + 1

            if frame is None:
                blank = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(blank, f"Lane {lane_num}  NO SIGNAL",
                            (80, 240), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 0, 255), 2)
                display_frames.append(blank)
                continue

            frame = cv2.resize(frame, (640, 480))
            results = model(frame, verbose=False)

            for r in results:
                for box in r.boxes:
                    cls_id   = int(box.cls[0])
                    cls_name = model.names[cls_id].lower()
                    conf     = float(box.conf[0])

                    is_vehicle   = cls_id in VEHICLE_CLASS_IDS
                    is_emergency = any(kw in cls_name
                                       for kw in EMERGENCY_KEYWORDS)

                    # Also check if test mode triggered an emergency
                    if test_emergency_lane == lane_num:
                        is_emergency = True

                    if is_vehicle or is_emergency:
                        counter.count_vehicle(lane_num, is_emergency)

                        x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
                        color = (0, 0, 255) if is_emergency else (0, 220, 0)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                        tag = f"{cls_name} {'[!EMERGENCY]' if is_emergency else ''} {conf:.2f}"
                        cv2.putText(frame, tag, (x1, max(y1 - 8, 12)),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 2)

            # Test‑mode emergency injection (no actual detection needed)
            if test_emergency_lane == lane_num:
                counter.count_vehicle(lane_num, True)   # ensure counted

            # Lane label
            cv2.putText(frame, f"Lane {lane_num}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            # Emergency banner on this lane's frame
            em_per_lane, _ = counter.get_emergency_status()
            if em_per_lane.get(lane_num, False):
                frame = draw_emergency_banner(frame, lane_num)

            display_frames.append(frame)

        # ── Signal controller ─────────────────────────────────────────────
        counts             = counter.get_counts()
        em_status, em_active = counter.get_emergency_status()

        # Find which lane is in emergency (first one found)
        em_lane = next((ln for ln, v in em_status.items() if v), None)

        controller.update(counts, em_status)
        signal_states = controller.get_states()

        fps = 1.0 / max(time.time() - t0, 1e-6)

        shared_data['lane_counts']      = counts
        shared_data['signal_states']    = signal_states
        shared_data['emergency_active'] = em_active
        shared_data['emergency_lane']   = em_lane
        shared_data['fps']              = fps

        # ── Build 2×2 grid ───────────────────────────────────────────────
        if len(display_frames) == 4:
            top    = np.hstack((display_frames[0], display_frames[1]))
            bottom = np.hstack((display_frames[2], display_frames[3]))
            grid   = np.vstack((top, bottom))
        elif display_frames:
            grid = display_frames[0]
        else:
            grid = np.zeros((480, 640, 3), dtype=np.uint8)

        # ── Global overlays on the grid ──────────────────────────────────
        cv2.putText(grid, f"FPS: {fps:.1f}",
                    (10, grid.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        if em_active:
            # Full‑width emergency banner on the grid
            ow, oh = grid.shape[1], 50
            overlay = grid.copy()
            cv2.rectangle(overlay, (0, 0), (ow, oh), (0, 0, 180), -1)
            cv2.addWeighted(overlay, 0.7, grid, 0.3, 0, grid)
            cv2.putText(grid,
                        f"EMERGENCY VEHICLE DETECTED  -  LANE {em_lane}  -  PRIORITY SIGNAL ACTIVATED",
                        (10, 34), cv2.FONT_HERSHEY_DUPLEX, 0.75,
                        (255, 255, 255), 2)

        # Test‑mode hint
        cv2.putText(grid, "Press E: toggle test emergency | Q: quit",
                    (10, grid.shape[0] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)

        grid = cv2.resize(grid, (960, 720))
        cv2.imshow("Multi-Lane Detection Dashboard", grid)

        # ── Key handling ─────────────────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('e'):
            # Cycle test emergency through lanes 1→2→3→4→off
            if test_emergency_lane is None:
                test_emergency_lane = 1
                print("[TEST] Emergency injected in Lane 1")
            elif test_emergency_lane < 4:
                test_emergency_lane += 1
                print(f"[TEST] Emergency injected in Lane {test_emergency_lane}")
            else:
                test_emergency_lane = None
                print("[TEST] Emergency cleared")

        # Decay test emergency after ~5 seconds
        if test_emergency_lane is not None:
            test_emergency_frames += 1
            if test_emergency_frames > int(fps * 5):
                test_emergency_frames = 0
                test_emergency_lane   = None
                print("[TEST] Emergency auto‑cleared after 5 s")

    for cap in cap_dict.values():
        cap.release()
    cv2.destroyAllWindows()
