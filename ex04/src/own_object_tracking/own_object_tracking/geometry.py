"""Camera projection and compact colored PointCloud2 helpers."""

from typing import Optional, Tuple

import numpy as np
from sensor_msgs.msg import PointField
from sensor_msgs_py import point_cloud2






def project_depth(
    depth_raw: np.ndarray,
    fx: float,
    fy: float,
    cx: float,
    cy: float,
    depth_scale: float,
    stride: int = 1,
    mask: Optional[np.ndarray] = None,
    max_depth: float = 3.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return camera-frame XYZ points plus their source pixel coordinates."""
    rows, cols = np.mgrid[0 : depth_raw.shape[0] : stride, 0 : depth_raw.shape[1] : stride]
    values = depth_raw[::stride, ::stride].astype(np.float32) * float(depth_scale)
    valid = (values > 0.05) & (values < max_depth)
    if mask is not None:
        valid &= mask[::stride, ::stride].astype(bool)
    u = cols[valid]
    v = rows[valid]
    z = values[valid]
    x = (u.astype(np.float32) - cx) * z / fx
    y = (v.astype(np.float32) - cy) * z / fy
    return np.column_stack((x, y, z)), u, v


def cloud_message(header, xyz: np.ndarray, rgb: np.ndarray):
    """Create an XYZRGB PointCloud2 using a vectorized structured array."""
    fields = [
        PointField(name="x", offset=0, datatype=PointField.FLOAT32, count=1),
        PointField(name="y", offset=4, datatype=PointField.FLOAT32, count=1),
        PointField(name="z", offset=8, datatype=PointField.FLOAT32, count=1),
        PointField(name="rgb", offset=12, datatype=PointField.FLOAT32, count=1),
    ]
    points = np.empty(len(xyz), dtype=point_cloud2.dtype_from_fields(fields))
    points["x"], points["y"], points["z"] = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    packed = (
        (rgb[:, 0].astype(np.uint32) << 16)
        | (rgb[:, 1].astype(np.uint32) << 8)
        | rgb[:, 2].astype(np.uint32)
    )
    points["rgb"].view(np.uint32)[:] = packed
    return point_cloud2.create_cloud(header, fields, points)
