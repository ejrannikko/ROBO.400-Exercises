# Install in the course WSL + Docker environment

[Back to the exercise README](README.md)

Use this guide if you already follow the
[ROBO.400 WSL2 + Docker instructions](https://github.com/NMKsas/robo400).
It reuses your **existing course container**, named `robo400`, and the
`ros2cont` service defined in `~/robo400/docker-compose.yml`.
A copy of this guide is also available in https://github.com/NMKsas/robo400/exercises/ex4/

Complete the course's WSL2, Docker Desktop integration, VS Code, and GUI setup,
including the [Exercise 1 ROS image setup](https://github.com/NMKsas/robo400/blob/main/exercises/ex1/ex1.md).
Your course Dockerfile must use ROS 2 Humble, such as
`osrf/ros:humble-desktop-full`; the initial plain Ubuntu image is insufficient.
You do not need a camera or USB forwarding for this recorded-data exercise.

Keep track of the two terminals:

| Terminal | Purpose |
| --- | --- |
| **WSL host** | Edit course Docker files, run Compose, open VS Code. |
| **Container** | Create `.venv`, verify the exercise, run Jupyter and RViz. |

## 1. Place the exercise in the mounted folder

Download or clone Exercise4 into `~/robo400/ros2env/src/Exercise4` in WSL.
That folder must directly contain `setup_venv.sh` and `notebooks/`.
Download the bag following [the README](README.md#download-the-recording) and
place it in `Exercise4/object_scan_001/`.

The course mount makes this same folder available inside Docker at
`/up/ros2env/src/Exercise4`. No `docker cp` is needed. Keep your work in this
mounted directory so it survives container replacement.

## 2. Add dependencies to your course Dockerfile

In your **WSL editor**, add this block to `~/robo400/Dockerfile`, after its
existing installation commands. Keep the earlier course dependencies:

```dockerfile
RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      python3-pip python3-venv python3-opencv python3-colcon-common-extensions \
      ros-humble-cv-bridge ros-humble-rosbag2-py \
      ros-humble-rosbag2-storage-default-plugins ros-humble-sensor-msgs-py \
      ros-humble-rviz2 libgl1-mesa-dri libglx-mesa0 mesa-utils && \
    rm -rf /var/lib/apt/lists/*
```

Recording dependencies in the Dockerfile keeps them available when you recreate
the container. The exercise's own Dockerfile is for the separate standalone
installation route; you do not replace the course Dockerfile with it here.

## 3. Enable notebook access in the course Compose file

Edit `~/robo400/docker-compose.yml` in WSL. Under the **existing** `ros2cont`
service, add `ports` and `shm_size`. Add the two rendering variables to its
existing `environment` list, keeping `DISPLAY` and all existing mounts:

```yaml
services:
  ros2cont:
    # Keep the existing build, container_name, tty, and volumes entries.
    ports:
      - "127.0.0.1:8888:8888"
    shm_size: "256m"
    environment:
      - DISPLAY=$DISPLAY
      - QT_X11_NO_MITSHM=1
      - LIBGL_ALWAYS_SOFTWARE=1
```

This is a fragment to merge into the existing file, not a replacement file.
If `ports` or `environment` already exists, update that entry instead of adding
a duplicate key. Keep the course X11 socket mount for RViz.

Port 8888 provides Jupyter access from your computer; RViz uses display
forwarding separately. Stop any other notebook server using port 8888 first.

## 4. Rebuild and enter the course container

Save work before rebuilding. Files outside the course's mounted folders and
packages installed only interactively may be lost when the container is
replaced. From a **WSL host terminal**:

```bash
cd ~/robo400
docker compose config --quiet
docker compose up -d --build
docker compose exec ros2cont bash
```

The Compose commands in this guide run from `~/robo400`, not from Exercise4.
If your Docker installation requires `sudo`, use it for the Docker commands
as described in the course setup.

## 5. Install and verify inside the container

In the **container terminal**:

```bash
cd /up/ros2env/src/Exercise4
bash setup_venv.sh
source ./activate_workspace.sh
python verify_install.py
```

**Compose does not run `verify_install.py` automatically.** Run it yourself
after setup. It should print `Environment check passed.`, the bag path, and
RGB/depth shapes. It checks imports and reads a frame pair; it does not test
your answers or RViz graphics.

Create and use `.venv` inside Docker. If this checkout already has a venv/build
created on the host, use a fresh exercise checkout and copy your notebook and
bag into it. Do not reuse host-generated `.venv`, `build`, or `install` folders.

## 6. Start Jupyter and open the notebook

In the **container terminal**, from the exercise root:

```bash
source ./activate_workspace.sh
cd notebooks
python -m notebook --ip=0.0.0.0 --port=8888 --ServerApp.port_retries=0 --no-browser --allow-root
```

Keep this terminal running. Open `http://localhost:8888` in your Windows browser
and enter the token printed by Jupyter. Open `detection_tracking.ipynb` and
select **Exercise4**. Keep token authentication enabled.

### Use your WSL VS Code session instead

Keep Jupyter running inside Docker. Open the exercise folder in your WSL
VS Code session, install Microsoft's **Python** and **Jupyter** extensions,
and open `notebooks/detection_tracking.ipynb`.

1. Select **Select Kernel → Select Another Kernel → Existing Jupyter Server**.
2. Enter `http://localhost:8888/?token=YOUR_TOKEN`, using the printed token.
3. Select **Exercise4** from that server and run cells with **Shift+Enter**.

Python must run on the container server. Selecting the WSL host's Python or
activating the container's `.venv` in WSL will not provide the ROS environment.
See [VS Code kernel selection](https://code.visualstudio.com/docs/datascience/jupyter-kernel-management).

## 7. Run RViz in the same container

Complete and export your notebook functions first. In a second **WSL host terminal**:

```bash
cd ~/robo400
docker compose exec ros2cont bash
```

Then, in that **container terminal**:

```bash
cd /up/ros2env/src/Exercise4
source ./activate_workspace.sh
ros2 launch exercise4_perception scan_object_tracking_rviz.launch.py \
  "bag_path:=${EXERCISE4_BAG_PATH}" \
  algorithm_module:=workspace.scan_algorithms
```

The node reads the bag itself; do not start a separate bag playback process.
RViz should open through the course GUI setup. If it cannot open the display,
check the course's GUI instructions. For OpenGL errors, run
`docker compose exec ros2cont glxinfo -B` from `~/robo400` in WSL to check rendering.

Stop Jupyter and the RViz launch with **Ctrl+C**. To stop the container, run
`docker compose stop` from `~/robo400` in WSL. Resume with `docker compose up -d`,
enter the container, and source the exercise activation script again.

Your files persist in the mount. If the WSL editor cannot save files created by
the root container user, follow the course's file-ownership guidance. Changes
to notebook functions require rerunning the export cell and restarting RViz.
