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

Then navigate to the notebook folder and open the notebook (with e.g. VSCode):

```bash
/detect-and-track/notebooks/detection_tracking.ipynb
```

## Bonus exercise
We weren't able to complete this exercise in a way that works as intended. The non-functional version can be launched from ```ex04```by running:

In one terminal (remember to build and source):

```bash
ros2 launch own_object_tracking object_tracking.launch.py
```

In another terminal from the rosbag_data folder:

```bash
ros2 bag play realsense_bag --loop
```

The realsense data can be found from the ROBO.400 Teams ex4 folder. Make sure that the realsense file has been renamed to 'realsense_bag'. This renaming was done due to it being more easier to read and write.

### Overview of the code

The own_object_tracking package provides a ROS 2 node for detecting and tracking multiple coloured objects using synchronized RGB and depth camera images.

The system uses colour segmentation to identify objects in the camera image and depth information to estimate their 3D positions. Each detected object is assigned a unique tracking ID, allowing it to be followed across consecutive frames.

The results are visualized using an annotated RGB image and 3D markers in RViz.

### Object Tracking Node

The main functionalty is implemented in object_tracking_node.py.

The node subscribes to three camera topics:

- RGB image.
- Aligned depth image.
- Camera information.

The RGB and depth images are synchronized before processing to ensure that corresponding frames are used together.

The processing pipeline consists of:

1. Image acquisition: Receives and converts the RGB and depth images.
2. Colour segmentation: Identifies objects based on their colour using functions from the external algorithm module.
3. Mask processing: Removes noise and extracts individual object regions.
4. 3D position estimation: Uses depth information and camera calibration to estimate the position and size of detected objects.
5. Object tracking: Assigns unique IDs and maintains object identities between frames.
6. Visualization: Generates an annotated RGB image and 3D markers showing object detections and movement.

The node publishes two topics:

- ~/overlay_image: Annotated RGB image showing detected objects, bounding boxes and tracking IDs.
- ~/markers: 3D markers showing object centres, bounding boxes, tracking trails and labels.

### Launch File

The object_tracking.launch.py file is used to start the object tracking node and optionally RViz.

It provides configurable launch arguments for camera topics, detection parameters and tracking settings. This allows the system to be adjusted without modifying the source code.

The main configurable parameters include:

- rgb_topic: RGB camera input topic.
- depth_topic: Aligned depth input topic.
- camera_info_topic: Camera calibration topic.
- min_area: Minimum size of detected objects.
- kernel_size: Morphological filtering kernel size.
- track_distance: Maximum distance for associating detections with existing tracks.
- max_depth: Maximum detection depth.
- mask_stride: Pixel sampling interval.
- max_missed_frames: Number of frames an object can be missing before its track is removed.
- rviz: Enables or disables RViz.

