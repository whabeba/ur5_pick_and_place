# ROS1 Sorting Robot Project Guide

This project implements a simulated 4-DOF robotic arm in Gazebo using ROS Noetic. The robot detects colored cubes on a table using a camera and sorts them.

## 1. Prerequisites (Ubuntu 20.04)

You need a working installation of ROS Noetic and Gazebo.

```bash
# Install ROS Noetic Desktop Full
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt install curl
curl -s https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
sudo apt update
sudo apt install ros-noetic-desktop-full

# Install Python Tools & Dependencies
sudo apt install python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool build-essential
sudo apt install ros-noetic-gazebo-ros-pkgs ros-noetic-gazebo-ros-control
sudo apt install ros-noetic-ros-controllers ros-noetic-cv-bridge
sudo apt install python3-opencv

# Initialize rosdep
sudo rosdep init
rosdep update
```

## 2. Installation

1.  Create a workspace:
    ```bash
    mkdir -p ~/catkin_ws/src
    cd ~/catkin_ws/src
    ```

2.  Copy the `simple_arm` folder generated here into `~/catkin_ws/src/`.

3.  Build the workspace:
    ```bash
    cd ~/catkin_ws
    catkin_make
    source devel/setup.bash
    ```

4.  Make scripts executable:
    ```bash
    chmod +x src/simple_arm/scripts/*.py
    ```

## 3. Running the Simulation

1.  **Launch the Simulation:**
    This command starts Gazebo, spawns the robot, loads controllers, and starts the vision processing node.
    ```bash
    roslaunch simple_arm main.launch
    ```

2.  **Start the Task Node:**
    In a new terminal (don't forget to `source devel/setup.bash`):
    ```bash
    rosrun simple_arm task_node.py
    ```

## 4. Components Explained

-   **`arm.xacro`**: Defines the robot geometry, joints, inertia, and Gazebo plugins (ros_control, camera).
-   **`control.yaml`**: Configures the PID gains for the joints.
-   **`vision_node.py`**: Subscribes to the camera, performs HSV color thresholding, and converts pixel coordinates to estimated 3D world coordinates.
-   **`task_node.py`**: A simple state machine that listens for object coordinates and commands the arm to move to them.

## 5. Testing Steps

1.  **Visual Check**: Verify the robot and two cubes (red/blue) appear in Gazebo.
2.  **Topic Check**: Run `rostopic list` to see `/simple_arm/camera1/image_raw` and `/simple_arm/detected_object`.
3.  **Camera View**: Run `rqt_image_view` to see what the robot sees.
4.  **Movement**: Publish a command manually to test joints:
    ```bash
    rostopic pub /simple_arm/joint1_position_controller/command std_msgs/Float64 "data: 1.0"
    ```
