#!/usr/bin/env bash
# Source this file from the extracted exercise directory.
WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONNOUSERSITE=1

if [[ ! -f "$WORKSPACE_DIR/.venv/bin/activate" ]]; then
  echo "Run ./setup_venv.sh before activating the exercise." >&2
  return 1 2>/dev/null || exit 1
fi
if [[ ! -f "$WORKSPACE_DIR/install/setup.bash" ]]; then
  echo "The ROS workspace is not built. Run ./setup_venv.sh." >&2
  return 1 2>/dev/null || exit 1
fi

# shellcheck disable=SC1091
case $- in *u*) exercise4_restore_nounset=true; set +u ;; *) exercise4_restore_nounset=false ;; esac
source /opt/ros/humble/setup.bash
# shellcheck disable=SC1091
source "$WORKSPACE_DIR/.venv/bin/activate"
# shellcheck disable=SC1091
source "$WORKSPACE_DIR/install/setup.bash"
if "$exercise4_restore_nounset"; then set -u; fi
unset exercise4_restore_nounset

export EXERCISE4_WORKSPACE="$WORKSPACE_DIR"
export EXERCISE4_BAG_PATH="${EXERCISE4_BAG_PATH:-$WORKSPACE_DIR/object_scan_001}"
export JUPYTER_PATH="$WORKSPACE_DIR/.venv/share/jupyter${JUPYTER_PATH:+:$JUPYTER_PATH}"
export MPLCONFIGDIR="$WORKSPACE_DIR/.cache/matplotlib"
mkdir -p "$MPLCONFIGDIR"
