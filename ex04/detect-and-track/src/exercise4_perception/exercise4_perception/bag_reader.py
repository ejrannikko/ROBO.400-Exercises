"""Small direct ROS 2 bag reader for configured aligned RGB-D topics."""

from pathlib import Path
from typing import Generator, Tuple

import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message


def image_to_numpy(message) -> np.ndarray:
    """Convert the encodings used in this exercise without copying when possible."""
    encoding = message.encoding.lower()
    if encoding in ("rgb8", "bgr8"):
        channels, dtype = 3, np.uint8
    elif encoding in ("16uc1", "mono16"):
        channels, dtype = 1, np.dtype(">u2" if message.is_bigendian else "<u2")
    else:
        raise ValueError(f"Unsupported image encoding: {message.encoding}")

    row_values = message.step // np.dtype(dtype).itemsize
    array = np.frombuffer(message.data, dtype=dtype).reshape(message.height, row_values)
    array = array[:, : message.width * channels]
    if channels == 3:
        array = array.reshape(message.height, message.width, channels)
        if encoding == "rgb8":
            array = array[..., ::-1]
    else:
        array = array.reshape(message.height, message.width)
    return np.ascontiguousarray(array)


def _stamp_ns(message) -> int:
    return int(message.header.stamp.sec) * 1_000_000_000 + int(message.header.stamp.nanosec)


def image_pairs(
    bag_path: str | Path,
    color_topic: str,
    depth_topic: str,
    tolerance_ms: float = 20.0,
) -> Generator[Tuple[np.ndarray, np.ndarray, int], None, None]:
    """Yield synchronized BGR color and aligned uint16 depth frames."""
    reader = rosbag2_py.SequentialReader()
    reader.open(
        rosbag2_py.StorageOptions(uri=str(Path(bag_path).resolve()), storage_id="sqlite3"),
        rosbag2_py.ConverterOptions(input_serialization_format="cdr", output_serialization_format="cdr"),
    )
    topic_types = {item.name: item.type for item in reader.get_all_topics_and_types()}
    for required in (color_topic, depth_topic):
        if required not in topic_types:
            raise ValueError(f"Bag does not contain required topic {required!r}")

    image_type = get_message("sensor_msgs/msg/Image")
    reader.set_filter(rosbag2_py.StorageFilter(topics=[color_topic, depth_topic]))
    pending = {}
    tolerance_ns = int(tolerance_ms * 1_000_000)

    while reader.has_next():
        topic, data, _ = reader.read_next()
        message = deserialize_message(data, image_type)
        pending[topic] = message
        if color_topic not in pending or depth_topic not in pending:
            continue
        color_stamp = _stamp_ns(pending[color_topic])
        depth_stamp = _stamp_ns(pending[depth_topic])
        delta = color_stamp - depth_stamp
        if abs(delta) <= tolerance_ns:
            yield (
                image_to_numpy(pending[color_topic]),
                image_to_numpy(pending[depth_topic]),
                max(color_stamp, depth_stamp),
            )
            pending.clear()
        elif delta < 0:
            del pending[color_topic]
        else:
            del pending[depth_topic]


def get_pair(
    bag_path: str | Path,
    pair_index: int,
    color_topic: str,
    depth_topic: str,
) -> Tuple[np.ndarray, np.ndarray, int]:
    """Read one synchronized pair by zero-based index."""
    if pair_index < 0:
        raise ValueError("pair_index must be non-negative")
    for index, pair in enumerate(image_pairs(bag_path, color_topic, depth_topic)):
        if index == pair_index:
            return pair
    raise IndexError(f"Bag has fewer than {pair_index + 1} synchronized pairs")


def get_camera_info(bag_path: str | Path, topic: str):
    """Return the first recorded aligned-depth CameraInfo message."""
    reader = rosbag2_py.SequentialReader()
    reader.open(
        rosbag2_py.StorageOptions(uri=str(Path(bag_path).resolve()), storage_id="sqlite3"),
        rosbag2_py.ConverterOptions(input_serialization_format="cdr", output_serialization_format="cdr"),
    )
    topic_types = {item.name: item.type for item in reader.get_all_topics_and_types()}
    if topic not in topic_types:
        return None
    message_type = get_message(topic_types[topic])
    reader.set_filter(rosbag2_py.StorageFilter(topics=[topic]))
    if not reader.has_next():
        return None
    _, data, _ = reader.read_next()
    return deserialize_message(data, message_type)
