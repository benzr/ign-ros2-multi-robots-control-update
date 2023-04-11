# modify ros2 control for multiple robots simulation

Multiple robots have each their own controller manager. Different namespaces are used to distinguish between robots. Standard version of ROS2 Control  (ROS2 foxy and Ignition Citadel) can't directly make use of namespaces. Minor changes are applied here to cope with this classical multi robots problem.

## base repos
The base repos are cloned from here :
```bash
git clone https://github.com/ros-controls/ros2_control.git -b foxy
git clone https://github.com/ros-controls/ros2_controllers.git -b foxy
git clone --depth 1 --branch 0.1.4 https://github.com/ros-controls/gz_ros2_control.git
```

## simple test package
A simple test package has been added to test the implementation of namespaces in ROS2 control.
It uses a very simple differential drive robot.
```bash
ros2 pkg create --build-type ament_python simple_test --node-name simple_test --dependencies rclpy geometry_msgs sensors_msgs
```
Apply usual changes
 - Update **setup.py** to share files at execution (add launch/*.launch.py, model/*.sdf, model/*.urdf, world/*.sdf, config/*.yaml) and change usual information on maintainer, description ....
 - Create a sdf world in **world** folder (here we use empty world)
 - Create a **model** folder with 2 robots. Note that the joints of the wheel's motor have different names in the 2 robots. This is just to check if the robot description is loaded correctly (i.e. takes namespaces into account)
 - Create a **config** with the .yaml files defining the controllers, one file per robot.
 - Create a **launch** folder with one launch file per robot. Note that gazebo ignition is started with robot1.

  