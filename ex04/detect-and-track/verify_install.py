"""Verify the portable exercise environment and local ROS bag."""

import os
from pathlib import Path

import cv2
import numpy as np

from exercise4_perception.scan_data import scan_frames
from exercise4_perception.geometry import project_depth
from exercise4_perception.scan_rviz_node import ScanObjectVisualizer


workspace = Path(os.environ.get("EXERCISE4_WORKSPACE", Path(__file__).resolve().parent))
bag = Path(os.environ.get("EXERCISE4_BAG_PATH", workspace / "object_scan_001"))
if not bag.exists():
    raise FileNotFoundError(f"ROS bag not found: {bag}")

frame = next(scan_frames(bag, limit=1))
assert frame["color"].dtype == np.uint8 and frame["color"].ndim == 3
assert frame["depth"].dtype == np.uint16 and frame["depth"].ndim == 2
assert cv2.__version__

print("Environment check passed.")
print(f"Bag: {bag}")
print(f"RGB shape: {frame['color'].shape}")
print(f"Depth shape: {frame['depth'].shape}")
