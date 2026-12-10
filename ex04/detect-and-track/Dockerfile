FROM osrf/ros:humble-desktop-full

# System dependencies persist when the container is recreated.
# Python notebook dependencies are installed into .venv by setup_venv.sh.
RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ca-certificates curl git unzip \
      python3-pip python3-venv python3-opencv python3-colcon-common-extensions \
      ros-humble-cv-bridge ros-humble-rosbag2-py \
      ros-humble-rosbag2-storage-default-plugins ros-humble-sensor-msgs-py \
      ros-humble-rviz2 libgl1-mesa-dri libglx-mesa0 mesa-utils && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /up/ros2env/src/Exercise4
CMD ["sleep", "infinity"]
