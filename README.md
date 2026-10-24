# Smart Footfall Counter & Restricted Zone Monitor

Reference implementation matching the project synopsis: YOLOv8 object detection +
ByteTrack multi-object tracking, bidirectional tripwire footfall counting,
point-in-polygon restricted-zone geofencing, CSV telemetry logging, and a live
annotated UI.

## 1. Project structure

```
smart_footfall_monitor/
├── main.py                # entry point: capture -> detect -> track -> analytics -> UI -> log
├── config.py               # all tunable settings (source, model, tripwire, zone)
├── requirements.txt
├── utils/
│   ├── geometry.py         # cross-product tripwire math + ray-casting point-in-polygon
│   └── csv_logger.py        # structured CSV telemetry writer
└── README.md
```

## 2. Setup

```bash
# (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

The first run of `main.py` will auto-download the `yolov8n.pt` weights
(~6 MB) via `ultralytics` if not already present.

**GPU acceleration:** if you have an NVIDIA GPU, install the CUDA build of
PyTorch first (see https://pytorch.org/get-started/locally/) before
installing `ultralytics`, so detection runs on GPU rather than CPU. On CPU
only, expect noticeably lower FPS than the ≥30 FPS target in the synopsis —
this is expected and worth noting in your demo/report as a hardware
dependency.

## 3. Running it

```bash
# Webcam, default settings, draw tripwire & zone interactively on first run
python main.py

# A pre-recorded MP4 instead of a live camera
python main.py --source path/to/video.mp4

# An RTSP IP camera
python main.py --source rtsp://username:password@ip:554/stream

# Force the interactive setup screen even if config.py already has values
python main.py --setup
```

### Interactive geometry setup
On first launch (or with `--setup`), a window opens on the first video frame:
1. **Click 2 points** to draw the footfall tripwire line.
2. **Click 3+ points** to outline the restricted zone polygon, then press
   **Enter** to confirm (or **`s`** to skip defining a zone).

You can hardcode these instead by editing `TRIPWIRE_LINE` and
`RESTRICTED_ZONE_POLYGON` in `config.py`, which skips the setup screen.

### While running
| Key | Action |
|-----|--------|
| `q` | Quit |
| `r` | Redraw tripwire / zone on the current frame |

### Output
- Live window: bounding boxes, track IDs, motion trails, IN/OUT counters,
  FPS, and a flashing red banner on active zone intrusions.
- `telemetry_log.csv` (path configurable via `--csv` or `config.CSV_LOG_PATH`):
  one row per line-crossing or zone-intrusion event, with timestamp,
  subject (track) ID, and event detail — ready for the "Export Telemetry
  Logs" deliverable (UC-5) and downstream analytics.

## 4. How it maps to the synopsis sections

| Synopsis section | Where it lives in code |
|---|---|
| 5. Pipeline steps 1–2 (acquisition, preprocessing) | `cv2.VideoCapture` + YOLO's internal preprocessing in `main.py` |
| 5. Step 3 (YOLOv8 detection) | `model.track(...)` in `main.py` |
| 5. Step 4 (ByteTrack association) | `tracker="bytetrack.yaml"` passed to `model.track` (ships with `ultralytics`) |
| 6.2 Bidirectional tripwire crossing (cross product) | `utils/geometry.py: cross_product_side`, `crossing_direction` |
| 6.3 Ray-Casting point-in-polygon | `utils/geometry.py: point_in_polygon_ray_casting` |
| 3.1 Automated Telemetry Logging | `utils/csv_logger.py` |
| 7.1 UC-2 Define Spatial Geometry | `GeometrySetup` class in `main.py` |
| 7.1 UC-3/UC-4 Live monitoring & alerts | UI rendering block in `main.py`'s main loop |

## 5. Suggested next steps for your write-up / demo

- **Benchmarking (Section 9.2):** log FPS over a test run and compare to your
  target (30–45 FPS). `fps_display` is already computed each frame — write it
  to a second CSV if you want a benchmark chart for your report.
- **Accuracy (Section 9.2):** manually count entries/exits in a short test
  video and compare against `count_in`/`count_out` to get your ">93%"
  accuracy figure.
- **Switch to a larger model** (`yolov8s.pt` / `yolov8m.pt` in `config.py`)
  if you have GPU headroom and want higher detection accuracy at the cost of
  some FPS — useful for the "high subject density" stress test in Section
  9.1.
- **Future scope items (Section 10.2)** — dashboard, facial recognition,
  IoT push notifications, heatmaps — are intentionally left out of this
  reference build so you can present them as your roadmap/future work,
  matching the synopsis.

## 6. Troubleshooting

- **`Could not open video source`**: check the webcam index (try `1`, `2`,
  ...) or confirm the RTSP URL/file path is correct and reachable.
- **Very low FPS on CPU**: this is expected without a CUDA GPU; use
  `yolov8n.pt` (already default) and consider resizing input frames smaller
  in `config.py`/`main.py` for a demo on modest hardware.
- **IDs keep changing (ID switching)**: increase lighting, reduce
  camera distance, or lower `CONFIDENCE_THRESHOLD` slightly so ByteTrack has
  more low-score boxes to associate with existing tracks (this is exactly the
  occlusion problem described in Section 4.2).
