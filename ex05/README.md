# Exercise 5: SLAM

This file includes instructions for running the code and answers to questions presented in the exercise instructions.

This exercise will help students to get familiar with localization, mapping and navigation for mobile robots.
You will create a virtual environment and map it with a mobile robot and lidar sensor. Then, navigation in this
map will be done.

## 1. TurtleBot simulation

The TurtleBot package as used in Exercise 3 is the starting point. To recall:

1. Simulation of TurtleBot and tele-operation https://docs.robotis.com/docs/systems/turtlebot3/simulation/gazebo_simulation (switch to ROS Humble version).

2. Instead of using an existing world, build a custom world in Gazebo. Your world needs to contain several rooms and objects within them. Be creative and build a challenging world to map.

3. Save the world, so that it can be launched directly from command line when initializing Gazebo.

**Solution and Demo:**

1. Installing dependencies and TurtleBot3 packages similar to Ex03 (Humble tab): https://docs.robotis.com/docs/systems/turtlebot3/quick_start_guide/pc_setup/ https://docs.robotis.com/docs/systems/turtlebot3/simulation/gazebo_simulation/.

    These are already included here under src/, so just build the workspace:

    ```bash
    colcon build --symlink-install
    ```

    Source your ROS2 installation and the TurtleBot3 workspace. Set also the required environment variables:

    ```bash
    export ROS_DOMAIN_ID=30 #TURTLEBOT3
    ```

    You can add these to your ~/.bashrc so that they don't have to be manually set for each new terminal session.

2. Launch an empty Gazebo world (with the robot) using:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_gazebo empty_world.launch.py
    ```

    Build the custom world in Gazebo.

3. Save the custom world. 

    A custom world has been created for this exercise. The house .sdf file can be found in
    
        src/turtlebot3_simulations/turtlebot3_gazebo/models/unknown_house

    and the .world file can be found in

        src/turtlebot3_simulations/turtlebot3_gazebo/worlds/

    Launch the custom world with the turtlebot with

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_gazebo turtlebot3_unknown_house.launch.py
    ```


## 2. SLAM

The objective of this task is to map the world you created with turtlebot and the laser scanner, by following the explanation here: https://emanual.robotis.com/docs/en/platform/turtlebot3/slam_simulation/ (switch to ROS Humble version).

1. Run the SLAM node with chartographer as described in 6.2.2.

2. Visualize all relevant topics in RVIZ while mapping. These include at least the TurtleBot, the map and the laserscan. Explain what you see.

3. Save the map and explain the contents of the created files.

4. Chartographer SLAM method has many parameters, as defined in the configuration file:
/opt/ros/humble/share/turtlebot3_cartographer/config/turtlebot3_lds_2d.lua

5. Demonstrate that the limitations in sensor capabilities affect the mapping performance. This is
possible by change the range of lidar sensor.
Reference : https://google-cartographer-ros.readthedocs.io/en/latest/algo_walkthrough.html

**Solution and Demo:**

1. Run the SLAM node with chartographer:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
    ```

    This launches RViz to visualize SLAM progress with TurtleBot3.
    
    In another terminal, run teleop_keyboard so we can move the robot and map the environment:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 run turtlebot3_teleop teleop_keyboard
    ```

2. Visualize relevant topics in RViz while mapping:

    In RViz, the default configuration needs to be modified slightly to visualize relevant topics. From the Displays panel under 'TF' and 'Frames' we leave 'base_footprint', 'base_link', 'map' and 'odom' checked. The are not strictly needed or required but help with perceiving the pose and orientation of the robot. we also add the RobotModel display to visualize the turtlebot. Under 'Description Topic' we set '/robot_description'. The RViz configuration has been saved to the RViz configuration file used by the launch file above, so no changes should be required. The configuration is shown in Fig. 1.

    <p align="center">
    <img src="images/rviz_config.png" width="800">
    <br>
    <em>Fig 1. Screenshot from RViz showing configuration and SLAM progress.</em>
    </p>

    From the image we can see that the turtlebot is mapping the unknown environment using the LiDAR measurements. The red dots represent the individual rays of the LiDAR. The created map is an occupancy grid where light grey cells repsesent areas without obstacles, black cells indicate obstacles like walls etc. The darker the color of the cell, the more likely it is that cell is occupied by an obstacle.

3. Save the map and explain contents of created files:

    Once we have mapped the whole area with teleoperation, we save the map by running

    ```bash
    ros2 run nav2_map_server map_saver_cli -f ~/map
    ```

    By default, this creates files 'map.pgm' and 'map.yaml' in the user's home directory. The file 'map.yaml' contains metadata of the created map, e.g. resolution, origin, image filename, while 'map.pgm' contains the image of the map, i.e. data. These files can be found here under 'data' folder. 
    
    The saved map is presented in Fig. 2.

    <p align="center">
    <img src="images/map.png" width="800">
    <br>
    <em>Fig 2. Image of the saved map.</em>
    </p>

4. Cartographer SLAM method has many parameters, as defined in the configuration file:
/opt/ros/humble/share/turtlebot3_cartographer/config/turtlebot3_lds_2d.lua

    The configuration file can also be found in:

        src/turtlebot3/turtlebot3_cartographer/config/

5. Demonstrate that the limitations in sensor capabilities affect the mapping performance. This is
possible by change the range of lidar sensor.

    A new cartographer config file has been created, where the range of LiDAR has been decreased from default value of 3.5 to 1.0:
    
    ```Lua
    TRAJECTORY_BUILDER_2D.max_range = 1.0
    TRAJECTORY_BUILDER_2D.missing_data_ray_length = 1.0
    ```

    This does not change the actual range of the LiDAR sensor but rather the maximum accepted LiDAR measurement distance by the Cartographer SLAM algorithm (in the input filtering phase). The parameter 'missing_data_ray_length' also needs to be adjusted as this is used to represent missing measurements beyond the maximum range.

    We can launch the simulation with the reduced range using:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True configuration_basename:='turtlebot3_lds_2d_limited_range.lua'
    ```

    When running the SLAM with this configuration, it becomes quickly apparent that the robot is not able to sufficiently localize or map it's environment. Espcecially with higher linear velocity control inputs. This phenomena is visualized in Fig. 3.

    <p align="center">
    <img src="images/rviz_limited_range.png" width="800">
    <br>
    <em>Fig 3. RViz visualization with limited LiDAR measurement range.</em>
    </p>

    Moving the turtlebot at the maximum linear velocity results in the map "lagging" behind.

## 3. Navigation

The objective of this task is to autonomously navigate the mapped world you have created, by following the explanation here: https://docs.robotis.com/docs/systems/turtlebot3/simulation/navigation_simulation (switch to ROS Humble version).

1. Run the navigation node with your created map. (For issues such as map not appearing in rviz refer to fixes given in 3.10)

2. Follow the correct steps to include an initial pose estimate via RVIZ.

3. Refine the localization by tele-operation of the TurtleBot.

4. Demonstrate the correct navigation of the TurtleBot to challenging goals in the world.

Navigation utilizes a global planner to define a path and a local planner to avoid obstacles while following the path.

5. Find out all sensors that the TurtleBot is using to navigate the map.

6. When navigation is running, several paths are projected forward of the TurtleBot, in different colors. Explain what these are.

7. The navigation stack has many parameters to change performance of navigation, based on the used robot. These parameters can be changed and are located in:

    /opt/ros/humble/share/turtlebot3_navigation2/param/burger.yaml

8. How do cost values (cost_scaling_factor) affect the shape of the path to navigate?

9. How does the obstacle radius (inflation_radius) affect the (local and global) navigation?

Use the configuration file (burger2.yaml) provided with the handout if the map does not appear in rviz2.

Open a fresh terminal and run the below commands to copy the burger2.yml to the respective directory. Remember to replace {file_path} with correct path where you downloaded the file.

```bash
$ sudo cp /{file_path}/burger2.yaml /opt/ros/humble/share/turtlebot3_navigation2/param
```

Launch navigation again as in the step 6.3.2 of the tutorial.

```bash
$ export TURTLEBOT3_MODEL=burger2
$ ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/map.yaml
```
 
References:

https://navigation.ros.org/tuning/index.html

https://navigation.ros.org/configuration/packages/configuring-costmaps.html

http://kaiyuzheng.me/documents/navguide.pdf

https://google-cartographer-ros.readthedocs.io/en/latest/index.html

https://navigation.ros.org/configuration/packages/configuring-costmaps.html

**Solution and Demo:**

1. Run the navigation node with your created map:

    First, start Gazebo simulation with correct turtlebot model:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_gazebo turtlebot3_unknown_house.launch.py
    ```

    Then we launch the navigation node, utilizing the created map from previous task:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:={path}/map.yaml
    ```

    Replace '{path}' with absolute or relative (to terminal) path to the map.yaml file. The saved map files are stored in folder 'data'.

2. Follow the correct steps to include an initial pose estimate via RVIZ:

    Don't get distracted by the errors shown by RViz. These errors will be resolved by estimating the initial pose of the robot as follows:

    (1) Click the '2D Pose Estimate' button in the RViz menu.

    (2) Click where to robot is actually located on the map and drag towards the direction it is facing.

    (3) Repeat steps 1 and 2 untils the LDS sensor data is overlaid on the saved ma

3. Refine the localization by tele-operation of the TurtleBot:

    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 run turtlebot3_teleop teleop_keyboard
    ```

    Move the robot back and forth to collect the surrounding environment information and narrow down the estimated location of the on the map (displayed with tiny green arrows). Terminate the teleop keyboard when done.

    The result should look something like what is shown in Fig. 4.

    <p align="center">
    <img src="images/rviz_initial_pose_estimate.png" width="800">
    <br>
    <em>Fig 4. Initial pose estimate in RViz.</em>
    </p>

4. Demonstrate the correct navigation of the TurtleBot to challenging goals in the world. Navigation utilizes a global planner to define a path and a local planner to avoid obstacles while following the path:

    (1) In RViz, click the 'Navigation2 Goal' button in the menu.

    (2) Click on the map to set the goal pose and drag towards desired direction to set goal orientation.

    Once the goal has been set, Nav2 plans the path and robot should start moving towards the goal.

    The robot is able to succesfully navigate to most of the set goals. Some goals, e.g. through the narrow back hallway result in aborted missions, at least with the used Nav2 configuration and settings.
    
    The path planning is demonstrated by placing cardboad boxes in the way of the robot, which are not present in the known global map:

    <p align="center">
    <img src="images/nav2_path2_boxes_gazebo.png" width="350" alt="Subfigure a">
    <br>
    <em>Fig 5. Cardboard boxes added to robot's path in Gazebo.</em>
    </p>

    Robot is able to succesfully go around the boxes toward the goal. The global and local goal paths are actively changing as the robot detects the boxes. This is visualized in Fig. 6.

    <p align="center">
    <img src="images/nav2_path2_start.png" width="495" alt="Subfigure a">
    <img src="images/nav2_path2_waypoint.png" width="495" alt="Subfigure b">
    <br>
    <em>Fig 6. (a) Robot at starting point in RViz. (b) Robot avoiding previously unknown obstacles while navigating towards the goal.</em>
    </p>

5. Find out all sensors that the TurtleBot is using to navigate the map:

    Turtlebot3 is equipped with the 2D LiDAR sensor (ros2 topic /scan), wheel encoders (ros2 topic /joint_states), and IMU (ros2 topic /imu). Reference: https://www.turtlebot.com/about/

    We can inspect the nodes that publish the sensor data from Turtlebot with:

    ```bash
    ros2 node list | grep turtlebot3
    ros2 node info <node> # E.g. /turtlebot3_laserscan
    ```

    And for the topics:

    ```bash
    ros2 topic info <topic> -v # E.g. /scan
    ```

    Inspecting the topics '/scan', 'joint_states' and '/imu' we can see that only '/scan' and '/joint_states' have active subscriptions.

    We can visualize this with rqt_graph:

    <p align="center">
    <img src="images/rqt_graph.png" width="800" alt="Subfigure a">
    <br>
    <em>Fig 7. rqt_graph visualizing the flow of sensor data in ROS2.</em>
    </p>
    
    We filter the graph to only include topics starting with '/turtlebot3*' and '/n*' (connected nav2 nodes). This also confirms that '/imu' topic is not used by Nav2. We can also see that LiDAR ('/scan') is used to build/update the local and global maps and by AMCL (Adaptive Monte-Carlo Localizer) for localizing the robot in the provided map. Wheel odometry is primarly used by Robot State Publisher for coordinate transorms.

    Alternatively, we could also see this information from the param config file (see below).

6. When navigation is running, several paths are projected forward of the TurtleBot, in different colors. Explain what these are:

    We can check these from the Displays menu in RViz. Red path corresponds to planned global path, shorter blue path corresponds to planned local path.

7. The navigation stack has many parameters to change performance of navigation, based on the used robot. These parameters can be changed and are located in: /opt/ros/humble/share/turtlebot3_navigation2/param/burger.yaml

    The configuration file is also located at:

        src/turtlebot3/turtlebot3_navigation2/param/humble/buger.yaml

8. How do cost values (cost_scaling_factor) affect the shape of the path to navigate:

    The cost_scaling_factor is a parameter for the inflation layer of both the local costmap and global costmap.
    Inflation layer consists of cells, each with a cost from 0 to 255 indicating whether the cell is unkown, free or occupied. 0 corresponds to free and 255 to occupied.

    cost_scaling_factor determines the gradient or "slope" of the inflation layer, and is inversely proportional to the cost of a cell. Setting this value higher will make the decay curve more steep. Reference: ROS Navigation Tuning Guide, Kaiyu Zheng, https://arxiv.org/pdf/1706.09068
    
    
    This is illustrated in Fig. 8 for the local map.

    <p align="center">
    <img src="images/cost_scaling_3.png" width="495" alt="Subfigure a">
    <img src="images/cost_scaling_6.png" width="495" alt="Subfigure b">
    <br>
    <em>Fig 8. (a) cost_scaling_factor = 3.0 (default value). (b) cost_scaling_factor = 6.0 (steeper decay).</em>
    </p>

    Lowering the scaling factor will result in the robot preferring to move in the middle of obstacles.

9. How does the obstacle radius (inflation_radius) affect the (local and global) navigation:

    Inflation radius controls how far the zero cost point is from the obstacle. This is illustrated in Fig. 9.

    <p align="center">
    <img src="images/inflation_radius_1.png" width="495" alt="Subfigure a">
    <img src="images/inflation_radius_05.png" width="495" alt="Subfigure b">
    <br>
    <em>Fig 9. (a) inflation_radius = 1.0 (default value). (b) inflation_radius = 0.5.</em>
    </p>

    This should be set at least 1.5-2 times the robot's radius for safe operation. Lower values allow the robot to navigate tighter spaces and robot can travel closer to walls.

## 4. Automated mapping

1. This tutorial follows Cartographer SLAM method. Name a few other existing SLAM methods? Compare them with Cartographer.

2. Mapping has now been done by tele-operating the robot. Develop an automatic approach that maps the environment without tele-operation. Robot motion generation from Ex. 3 can be used to explore the environment automatically. What criteria are important to evaluate whether mapping is progressing correctly or is completed?

**Solution and Demo:**

1. Name a few other existing SLAM methods? Compare them with Cartographer:

    #### Cartographer SLAM

    - Grid-based method: Represents the environment using occupancy grids, divided into smaller submaps.

    - Two-stage operation: Local and global SLAM.

    - Scan matching (local) pose estimation: Matches incoming LiDAR scans against existing submaps to estimate robot pose.

    - Pose graph ptimization with loop closure for (global) localization: Uses pose graphs to optimize robot poses over a trajectory. Loop closure corrects accumulated errors when robot revisits a location.

    Reference: https://google-cartographer.readthedocs.io/en/latest/

    #### Hector Mapping SLAM

    - Grid-based method: Represents the environment using occupancy grid.
    
    - Scan matching odometry and localization: Matches incoming LiDAR scans against existing map to estimate robot pose and for localization.

    - Only LiDAR data is required (no odometry), requires accurate and fast LiDAR updates.

    Reference: https://wiki.ros.org/hector_mapping

    #### SLAM Toolbox SLAM

    - Grid-based method: Represents the environment using occupancy grid.

    - Pose graph otimization with loop closure.

    - Scan matching odometry: Matches LiDAR scans to estimate relative robot poses and refine odometry.

    Reference: https://github.com/SteveMacenski/slam_toolbox

    #### Extended Kalman Filter (EKF) SLAM

    - Filtering + Feature-based method: Environment is represented with landmarks. Observed landmarks are compared with known landmarks to find associations (to known landmarks) and also to find new landmarks. New landmarks are augmented in the robot's state vector.

    Reference: https://se.mathworks.com/help/nav/ref/ekfslam.html

2. Autonomous mapping without teleoperation:

    A simple Python node based on Frontier Exploration is developed for the autonomous mapping with TurtleBot3. This is by far not an optimal solution and further development should be done.

    #### 1. Start Gazebo simulation with TurtleBot3
    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_gazebo turtlebot3_unknown_house.launch.py
    ```
    #### 2. Start cartographer SLAM with RViz visualization
    ```bash
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
    ```

    #### 3. Start exploration node for automated mapping
    ```bash
    ros2 launch turtlebot3_autonomous_exploration explorer.launch.py
    ```

    One idea that could be used to deduce whether mapping is done is to try and from a closed loop of obstacles / occupied cells and see if there are any unexplored areas inside that loop.