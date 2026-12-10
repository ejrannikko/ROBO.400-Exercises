#!/usr/bin/env bash
set -euo pipefail

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROS_SETUP="/opt/ros/humble/setup.bash"
BAG_DIR="${EXERCISE4_BAG_PATH:-$WORKSPACE_DIR/object_scan_001}"

if [[ ! -f "$ROS_SETUP" ]]; then
  echo "ROS 2 Humble was not found at $ROS_SETUP" >&2
  exit 1
fi
if ! command -v colcon >/dev/null 2>&1; then
  echo "colcon is required. Install python3-colcon-common-extensions." >&2
  exit 1
fi
if [[ ! -f "$BAG_DIR/metadata.yaml" || ! -s "$BAG_DIR/object_scan_001_0.db3" ]]; then
  echo "The object_scan_001 recording is missing or incomplete at $BAG_DIR." >&2
  echo "Download it from the course Microsoft Teams channel and follow README.md before setup." >&2
  exit 1
fi

cd "$WORKSPACE_DIR"
export PYTHONNOUSERSITE=1

if [[ ! -d .venv ]]; then
  /usr/bin/python3 -m venv --system-site-packages .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install -r requirements.txt

# shellcheck disable=SC1091
set +u
source "$ROS_SETUP"
set -u
if ! python -c 'import cv2, cv_bridge, rosbag2_py, rclpy, sensor_msgs_py; from ament_index_python.packages import get_package_share_directory; get_package_share_directory("rviz2")' >/dev/null 2>&1; then
  echo "Required ROS/Python modules are missing." >&2
  echo "Install the ROS and Python prerequisites listed in README.md." >&2
  exit 1
fi
colcon build --base-paths "$WORKSPACE_DIR/src" \
  --packages-select exercise4_perception --symlink-install

python -m ipykernel install --prefix "$WORKSPACE_DIR/.venv" \
  --name exercise4 \
  --display-name "Exercise4"

cat <<'EOF'

Environment ready. In every new terminal, run:
  source ./activate_workspace.sh
EOF
