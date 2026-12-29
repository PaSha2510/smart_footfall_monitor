"""
CSV telemetry logger for the Smart Footfall Counter & Restricted Zone Monitor.

Row format (5 columns, header included):
    timestamp, event_type, track_id, detail, geometry_name

    LINE_CROSSING rows:   detail = "IN" or "OUT",  geometry_name = tripwire name
    ZONE_INTRUSION rows:  detail = "",              geometry_name = zone name

This mirrors the original 4-column format used before multi-geometry support
was added, with one extra column (geometry_name) so telemetry stays
meaningful when a camera has more than one tripwire or zone.
"""

import csv
import datetime
import os
import threading


class CSVTelemetryLogger:
    def __init__(self, path):
        self.path = path
        self._lock = threading.Lock()
        file_is_new = not os.path.exists(path) or os.path.getsize(path) == 0
        self._file = open(path, "a", newline="", encoding="utf-8")
        self._writer = csv.writer(self._file)
        if file_is_new:
            self._writer.writerow(
                ["timestamp", "event_type", "track_id", "detail", "geometry_name"]
            )
            self._file.flush()

    def _timestamp(self):
        return datetime.datetime.now().isoformat(timespec="milliseconds")

    def log_crossing(self, track_id, direction, line_name="Tripwire"):
        with self._lock:
            self._writer.writerow(
                [self._timestamp(), "LINE_CROSSING", track_id, direction, line_name]
            )
            self._file.flush()

    def log_intrusion(self, track_id, zone_name="Zone"):
        with self._lock:
            self._writer.writerow(
                [self._timestamp(), "ZONE_INTRUSION", track_id, "", zone_name]
            )
            self._file.flush()

    def close(self):
        with self._lock:
            if self._file and not self._file.closed:
                self._file.close()