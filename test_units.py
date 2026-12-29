import csv, os, tempfile
import numpy as np
from utils.geometry import (cross_product_side, crossing_direction,
                            point_in_polygon_ray_casting, bottom_center_anchor)
from utils.csv_logger import CSVTelemetryLogger

results = {}

# UT-06 Cross-product: points on opposite sides of a line have opposite signs
a = cross_product_side(500, 380, 100, 400, 900, 400)
b = cross_product_side(500, 420, 100, 400, 900, 400)
results["UT-06"] = a * b < 0

# UT-07 Ray casting: inside/outside a rectangle
rect = [(0, 0), (100, 0), (100, 100), (0, 100)]
results["UT-07"] = point_in_polygon_ray_casting((50, 50), rect) is True and \
                   point_in_polygon_ray_casting((150, 50), rect) is False

# UT-08 Bottom-centre anchor of box (100, 50, 200, 250) = (150, 250)
results["UT-08"] = bottom_center_anchor((100, 50, 200, 250)) == (150.0, 250)

# UT-09 / UT-10 CSV logger: header and rows
path = os.path.join(tempfile.mkdtemp(), "t.csv")
lg = CSVTelemetryLogger(path)
lg.log_crossing(5, "IN", "Tripwire 1")
lg.log_intrusion(7, "Zone 1")
lg.close()
rows = list(csv.reader(open(path, encoding="utf-8")))
results["UT-09"] = rows[0] == ["timestamp", "event_type", "track_id", "detail", "geometry_name"]
results["UT-10"] = len(rows) == 3 and rows[1][1] == "LINE_CROSSING" and rows[2][1] == "ZONE_INTRUSION"

for k in sorted(results):
    print(k, "PASS" if results[k] else "FAIL")