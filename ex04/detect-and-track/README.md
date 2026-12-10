# OpenCV detection and tracking with ROS 2

![Ten-second RViz preview of the point cloud and tracked objects](rviz_running_10s.gif)

Learn detection and tracking with OpenCV and NumPy using RGB-D images extracted
from ROS sensor messages. Complete four functions in
[`notebooks/detection_tracking.ipynb`](notebooks/detection_tracking.ipynb), test
and export them, then view your detections and tracks in RViz.

Bag reading, camera poses, depth projection, ROS publishers, point clouds,
markers, and the RViz layout are already implemented.

## Choose one installation guide

| Environment | Installation guide | Where the exercise runs |
| --- | --- | --- |
| Local Ubuntu 22.04 with ROS 2 Humble | [Local Linux installation](install_linux.md) | Directly on your computer, using `.venv`. |
| The course's WSL2 + Docker setup | [Course WSL + Docker installation](install_wsl_docker.md) | Inside your existing `robo400` course container. |
| A separate Docker container just for Exercise4 | [Standalone Docker installation](install_docker.md) | Inside the supplied Ubuntu/ROS container; no host ROS installation needed. |

**Follow one guide from start to finish.** Each explains installation,
verification, opening the notebook in a browser or VS Code, and launching RViz.
Container guides label commands as **host** or **container** commands. Create
and use the venv in the environment you choose; do not share a host-created
venv or ROS build with a container.

The [course setup repository](https://github.com/NMKsas/robo400) provides the
WSL2 and Docker background. Our course guide adds the Exercise4-specific steps.

## Download the recording

Download `object_scan_001` from the **course Microsoft Teams channel**.
Your exercise root must contain:

```text
Exercise4/
  setup_venv.sh
  activate_workspace.sh
  verify_install.py
  notebooks/
    detection_tracking.ipynb
  object_scan_001/
    metadata.yaml
    object_scan_001_0.db3
```

The package already contains `metadata.yaml`; the approximately 1 GB `.db3`
recording is downloaded separately. Place it in the existing `object_scan_001/`
folder, avoiding an extra nested folder. Use the supplied recording because the
reference images and camera poses correspond to it. It contains RGB, aligned
depth, and camera calibration. No physical camera is required.

For Docker, download the recording on the host into the mounted exercise
folder. It then appears inside the container automatically. Recordings are
excluded from Git by `.gitignore`.

## Check the installation

Every installation guide includes this step after setup and activation:

```bash
python verify_install.py
```

Expect `Environment check passed.`, the bag path, and RGB/depth shapes. The
script checks required imports and reads one RGB-D pair. It does not grade
answers or verify RViz graphics. **Docker Compose does not run this script
or the venv setup automatically.** Run the commands in your chosen guide.

## Complete the exercise

1. Open the notebook with the **Exercise4** kernel using your installation guide.
2. Read each task, implement its function, and run its checks and comparison figure.
3. Complete the written responses and run the export cell to save your functions
   into `src/exercise4_perception/workspace/scan_algorithms.py`.
4. Launch the supplied RViz visualization using your guide. Your exported
   functions control the detections and tracks.
5. Follow the notebook's submission instructions. Task 8 is an optional bonus.

After changing a function, rerun its cell, checks, and export cell, then restart
RViz. Exported functions should use their arguments and the supplied `cv2` and
`np` imports; variables elsewhere in the notebook are not exported.

## Files you will use

- `notebooks/detection_tracking.ipynb`: exercise, hints, and checks.
- `src/exercise4_perception/`: supplied helpers, ROS node, RViz configuration,
  and the algorithm export target.
- `setup_venv.sh`: create `.venv`, install Python dependencies, and build the package.
- `activate_workspace.sh`: source in every new exercise terminal.
- `verify_install.py`: check the environment and recording.
- `Dockerfile` and `docker-compose.yml`: the standalone container option.

## License

Copyright 2026 KulunuOS. This repository is licensed under the
[Apache License 2.0](LICENSE).
