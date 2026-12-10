# Install on local Linux

[Back to the exercise README](README.md)

Use this guide to run directly on **Ubuntu 22.04 with ROS 2 Humble**.
All commands run in your Ubuntu terminal. For another Ubuntu release, use the
[standalone container](install_docker.md) to obtain the required environment.

## 1. Prepare Ubuntu and ROS

Install ROS 2 Humble Desktop using the
[official Ubuntu installation instructions](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html).
Complete the repository configuration and desktop installation before continuing.

Install the exercise dependencies:

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv python3-opencv \
  python3-colcon-common-extensions ros-humble-cv-bridge \
  ros-humble-rosbag2-py ros-humble-rosbag2-storage-default-plugins \
  ros-humble-sensor-msgs-py ros-humble-rviz2
```

## 2. Download the exercise and recording

Download or clone the Exercise4 package from the course area. Open a terminal
in its root directory, which contains `setup_venv.sh` and `notebooks/`.
Download the recording using the [README instructions](README.md#download-the-recording).
Allow approximately 4 GB for the exercise, recording, and Python environment,
in addition to the ROS installation.

## 3. Build the environment and verify it

From the exercise root:

```bash
bash setup_venv.sh
source ./activate_workspace.sh
python verify_install.py
```

Setup creates `.venv`, installs Python dependencies, builds the supplied ROS
package, and registers the **Exercise4** notebook kernel. The venv uses the
system ROS/OpenCV libraries; use this environment for the notebook.

Verification should print `Environment check passed.`, the bag path, and RGB
and depth image shapes. It checks imports and reads one RGB-D pair; it does
not check your answers or open RViz. Resolve any error before continuing.

If you keep the recording elsewhere, set `EXERCISE4_BAG_PATH` to its absolute
directory path before setup and activation in each new terminal.

## 4. Open the notebook

Choose either the browser or VS Code.

### Browser

From the exercise root:

```bash
source ./activate_workspace.sh
cd notebooks
python -m notebook
```

Open `detection_tracking.ipynb` and select **Exercise4**. Keep the terminal
running while you work.

### VS Code

Install Microsoft's **Python** and **Jupyter** extensions. Close existing
VS Code windows, then open it from a sourced terminal in the exercise root:

```bash
source ./activate_workspace.sh
code .
```

Open `notebooks/detection_tracking.ipynb`. Select **Select Kernel → Exercise4**.
If it is not listed, choose **Select Another Kernel → Python Environments**
and select this exercise's `.venv/bin/python`. Run cells with their play button
or **Shift+Enter**. This option does not require starting a browser notebook server.

If ROS imports fail, confirm the kernel and reopen VS Code from the activated
terminal. See [VS Code notebook instructions](https://code.visualstudio.com/docs/datascience/jupyter-notebooks).

## 5. Launch RViz

Complete the four functions, pass their checks, and run the notebook export
cell. Open a second Ubuntu terminal in the exercise root:

```bash
source ./activate_workspace.sh
ros2 launch exercise4_perception scan_object_tracking_rviz.launch.py \
  "bag_path:=${EXERCISE4_BAG_PATH}" \
  algorithm_module:=workspace.scan_algorithms
```

The supplied node reads the bag and publishes your detections and tracks.
You do not need a separate `ros2 bag play` process. RViz shows the point cloud
above the RGB overlay. If you edit your functions, rerun the notebook export
cell and restart the launch command.

Stop RViz with **Ctrl+C** in its terminal. In every new terminal, source
`activate_workspace.sh` before running the exercise; setup is only needed
again for dependency changes or a new installation.
