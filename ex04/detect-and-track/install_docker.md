# Install a standalone Exercise4 container

[Back to the exercise README](README.md)

Use this guide for a separate container dedicated to Exercise4. The supplied
[Dockerfile](Dockerfile) provides **Ubuntu 22.04, ROS 2 Humble Desktop, OpenCV,
RViz, and the system dependencies**. The setup script then creates the Python
venv and builds the exercise inside the container. No existing course container
or host ROS installation is required.

## 1. Prepare Docker and a graphical host

Use a Linux desktop with X11/XWayland, or Windows 11 with WSL2, WSLg, and
Docker Desktop's WSL integration. This Compose file forwards an X11 socket;
it does not supply a browser-based desktop or a macOS display configuration.

- Linux: follow [Docker Engine installation](https://docs.docker.com/engine/install/ubuntu/),
  including the Compose plugin.
- Windows: follow the WSL2, Docker Desktop, and display prerequisites in the
  [course setup](https://github.com/NMKsas/robo400). Use WSL terminals below.

On the host, confirm `docker compose version` works and Docker is running.
If Docker requires `sudo` on your Linux system, use it for Docker commands.
Allow several GB for the image plus approximately 4 GB for the exercise,
recording, and venv. The GUI needs a working `DISPLAY` and `/tmp/.X11-unix` socket.

## 2. Download and start

In **WSL Ubuntu or your Linux host**, download or clone this exercise into
`~/Exercise4` (the example folder used below). This folder must directly contain
`Dockerfile`, `docker-compose.yml`, and `setup_venv.sh`.
Download the recording from the course Microsoft Teams channel and place it in
`Exercise4/object_scan_001/` following [the README](README.md#download-the-recording). The whole exercise directory
is mounted inside the container, so no `docker cp` step is needed.

From a **WSL or Linux host terminal**, run:

```bash
cd ~/Exercise4
docker compose up -d --build
docker compose exec ros2cont bash
```

Run these commands from WSL on Windows, not PowerShell: RViz uses the WSLg
X11 socket and `DISPLAY`. The image download needs several additional GB of
disk space. If port 8888 is already in use, stop your other notebook server
before starting this container.

## 3. Set up and verify inside the container

The new terminal is inside the container at `/up/ros2env/src/Exercise4`.
Run the following there:

```bash
bash setup_venv.sh
source ./activate_workspace.sh
python verify_install.py
```

**Compose does not run setup or `verify_install.py` automatically.** The check
should print `Environment check passed.`, the bag path, and RGB/depth shapes.
It checks imports and reads a frame pair; it does not test your answers or
RViz graphics. Resolve errors before continuing.

Setup creates the exercise `.venv`, builds the ROS package, and registers the
**Exercise4** kernel. Build and use this environment inside Docker. If you
previously set up the same checkout on the host, use a fresh checkout for Docker
and copy only your notebook and recording into it; venvs and ROS builds contain
paths specific to the environment where they were created.

Your notebooks, exported functions, recording, `.venv`, and build files persist
in the mounted host directory when the container is stopped or replaced. If
VS Code in WSL cannot save a file created by the root container user, follow the
[file-ownership guidance in the course setup](https://github.com/NMKsas/robo400#general-tips)
for your Exercise4 directory.

## 4. Start Jupyter

In the same **container terminal**, run:

```bash
source ./activate_workspace.sh
cd notebooks
python -m notebook --ip=0.0.0.0 --port=8888 --ServerApp.port_retries=0 --no-browser --allow-root
```

Keep this terminal running. Open `http://localhost:8888` in your host browser
and enter the token printed in the terminal. Open `detection_tracking.ipynb`
and select **Exercise4**. Token authentication remains enabled.

Compose already maps host port 8888 to the container. The mapping is limited
to localhost. RViz uses display forwarding separately; it does not use this port.

### Alternatively, use VS Code with the container kernel

Keep the container's Jupyter server running. In your **host VS Code** session (WSL on Windows), install Microsoft's **Python** and **Jupyter** extensions and open
`notebooks/detection_tracking.ipynb` from the exercise folder.

1. Click **Select Kernel → Select Another Kernel → Existing Jupyter Server**.
2. Enter `http://localhost:8888/?token=YOUR_TOKEN`, replacing `YOUR_TOKEN` with
   the token printed by Jupyter. Use `localhost`, not the container hostname.
3. Select the **Exercise4** kernel from that server.
4. Run the notebook cells in order using the play button or **Shift+Enter**.

This runs Python inside Docker with the activated ROS environment. Do not
select the host's Python interpreter or try to activate the container's
`.venv` from the host. The notebook export cell writes your functions into the
mounted package, where the container's ROS node reads them.

Reference: [VS Code Jupyter kernels and existing servers](https://code.visualstudio.com/docs/datascience/jupyter-kernel-management).

## 5. Start RViz in a second terminal

After completing and exporting the notebook functions, open another **WSL or
Linux host terminal** in the exercise directory:

```bash
docker compose exec ros2cont bash
```

Then run **inside the container**:

```bash
source ./activate_workspace.sh
ros2 launch exercise4_perception scan_object_tracking_rviz.launch.py \
  "bag_path:=${EXERCISE4_BAG_PATH}" \
  algorithm_module:=workspace.scan_algorithms
```

The supplied node reads the bag itself; no separate `ros2 bag play` is needed.
RViz opens through WSLg/Linux display forwarding. Software OpenGL
rendering is enabled in Compose so a dedicated GPU is not required; rendering
speed depends on your CPU. Both the perception node and RViz run in the same
container.

If RViz reports that it cannot open the display, first check that your host GUI
setup works and that `echo "$DISPLAY"` and `ls /tmp/.X11-unix` show a display and
its socket in your WSL/Linux host terminal. On native Linux, an X11 authorization
error may require `xhost +si:localuser:root` in the host graphical terminal;
revoke that access afterward with `xhost -si:localuser:root`.
For an OpenGL error, `docker compose exec ros2cont glxinfo -B` checks the
container's rendering connection.

## 6. Stop and resume

Stop Jupyter and the RViz launch with **Ctrl+C** in their terminals. From the
**host exercise directory**, stop the container:

```bash
docker compose stop
```

To resume, use `docker compose up -d`, open a container terminal with
`docker compose exec ros2cont bash`, and source `activate_workspace.sh` again.
You only need to rerun setup after changes to dependencies or a fresh checkout.
