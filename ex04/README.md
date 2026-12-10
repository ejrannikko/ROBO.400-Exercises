# Exercise 4: Computer vision
The github repository for this exercise is hosted at https://github.com/KulunuOS/detect-and-track

All of the files in the detect-and-track directory is from the above linked repository. The files have been kept here to make sure both users of this repository can run the code in the exercise notebook. The only modifications have been made into the detect-and-track/notebooks/detection_tracking.ipynb file where the answers to the questions can be found.

For the necessary videos for this exercise, you can follow the guide found on the above linked repository. In short, you need to find from the ROBO.400 Teams Ex04 folder the object_scan_001 folder and paste its contents to ```detect-and-track/object_scan_001```. After this the folder should contain ```metadata.yaml```and ```object_scan_001_0.db3```

**Activating notebook**

Install dependencies:

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv python3-opencv \
  python3-colcon-common-extensions ros-humble-cv-bridge \
  ros-humble-rosbag2-py ros-humble-rosbag2-storage-default-plugins \
  ros-humble-sensor-msgs-py ros-humble-rviz2
```

Actvate the virtual environment first by navigating to ```ex04/detect-and-track``` and then running:

```bash
bash setup_venv.sh
source ./activate_workspace.sh
python verify_install.py
```

Then navigate to the notebook folder:

```bash
/detect-and-track/notebooks/detection_tracking.ipynb
```

