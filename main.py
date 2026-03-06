import threading
import time
import os
from src.detection import run_detection
from simulation.traffic_simulation import TrafficSimulation

def main():
    print("Starting Smart Traffic AI with 4 video feeds...")
    
    # Shared data structure (emergency_lane = which lane has active priority)
    shared_data = {
        'lane_counts': {1: 0, 2: 0, 3: 0, 4: 0},
        'signal_states': {1: "GREEN", 2: "RED", 3: "RED", 4: "RED"},
        'emergency_active': False,
        'emergency_lane': None,
        'fps': 0.0
    }
    
    # Define the 4 video sources (can be files or camera indices)
    video_sources = [
        "data/lane1.mp4",
        "data/lane2.mp4",
        "data/lane3.mp4",
        "data/lane4.mp4"
    ]
    
    # Check if files exist, fallback to 0 if not (just to keep it running for user to see)
    actual_sources = []
    for i, src in enumerate(video_sources):
        if os.path.exists(src):
            actual_sources.append(src)
            print(f"Lane {i+1} -> Using video file: {src}")
        else:
            # Fallback logic: if a user hasn't provided the 4 videos, use a default if it exists
            default_vid = "data/traffic_video.mp4"
            if os.path.exists(default_vid):
                actual_sources.append(default_vid)
                print(f"Lane {i+1} -> File not found, using default: {default_vid}")
            else:
                actual_sources.append(0)
                print(f"Lane {i+1} -> File not found, using webcam 0 as fallback")

    # Start detection thread
    detection_thread = threading.Thread(target=run_detection, args=(actual_sources, shared_data))
    detection_thread.daemon = True # Thread stops when main program stops
    detection_thread.start()
    
    # Start Pygame simulation loop in the main thread
    sim = TrafficSimulation()
    
    while sim.running:
        sim.run_frame(shared_data)
        
    sim.quit()
    print("Simulation ended.")

if __name__ == "__main__":
    main()
