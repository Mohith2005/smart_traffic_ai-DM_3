import urllib.request
import os

os.makedirs("data", exist_ok=True)

# These are real traffic-related sample videos from public repositories
traffic_videos = [
    # Lane 1 - highway traffic (cars visible)
    ("https://github.com/niconielsen32/ComputerVision/raw/master/trafficDetector/traffic.mp4",
     "data/lane1.mp4"),
    # Lane 2 - intersection camera
    ("https://github.com/niconielsen32/ComputerVision/raw/master/trafficDetector/traffic.mp4",
     "data/lane2.mp4"),
    # Pexels-style traffic: use a different traffic video
    ("https://github.com/opencv/opencv/raw/master/samples/data/vtest.avi",
     "data/lane3.mp4"),
    # Another traffic video
    ("https://github.com/opencv/opencv/raw/master/samples/data/vtest.avi",
     "data/lane4.mp4"),
]

for url, filename in traffic_videos:
    print(f"Downloading {filename} from {url}...")
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response, open(filename, 'wb') as f:
            data = response.read()
            f.write(data)
        size = os.path.getsize(filename)
        print(f"  Downloaded {filename}: {size/1024:.1f} KB")
    except Exception as e:
        print(f"  Failed: {e}")

print("Done downloading.")
