# Exercise 4: Computer vision
The github repository for this exercise is hosted at https://github.com/KulunuOS/detect-and-track

This exercise combines computer vision with ROS 2: camera images and aligned depth are extracted from the local
object_scan_001 ROS bag, detection and tracking are implemented with OpenCV and NumPy, and the results
are visualized with the supplied ROS 2/RViz implementation. The colored parts stay fixed while the RGB-D camera
moves.

You will implement **four short functions** and two brief written responses. Bag reading, depth projection, camera
poses, point clouds, markers, image overlays, and the RViz layout are already implemented. You only export your
tested functions and run the provided launch command.

**Learning goals**
1. read RGB and aligned-depth sensor inputs from a ROS 2 bag;
2. implement object detection with OpenCV using HSV segmentation, morphology, and connected components;
3. implement multi-object tracking with nearest-neighbor association;
4. connect the tested computer-vision functions to a supplied ROS 2 node;
5. inspect 2D detections, 3D point clouds, boxes, and tracks in RViz;
6. explain how OpenCV processing and ROS 2 visualization form one perception pipeline.

Red, orange, yellow, green, and blue objects are detected and tracked. Neutral gray, white, and black objects are
outside the scope of this color-segmentation exercise.

**The specific instructions, solutions and answers for this exercise can be found in the detection_tracking.ipynb notebook in:**
    ```/detect-and-track/notebooks```