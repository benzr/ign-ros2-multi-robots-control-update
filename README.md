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
Apply usual changes :
 - Update **setup.py** to share files at execution (add launch/*.launch.py, model/*.sdf, model/*.urdf, world/*.sdf, config/*.yaml) and change usual information on maintainer, description ....
 - Create a sdf world in **world** folder (here we use empty world)
 - Create a **model** folder with 2 robots. Note that the joints of the wheel's motor have different names in the 2 robots. This is just to check if the robot description is loaded correctly (i.e. takes namespaces into account)
 - Create a **config** with the .yaml files defining the controllers, one file per robot.
 - Create a **launch** folder with one launch file per robot. Note that gazebo ignition is started with robot1.

Note : The latest version of the robot uses a macro to define it. Hence, all the joints have the same names on the two robots. Namespaces are used to control the right joints on the right robot. In section [here](#test-namespaces-on-velocity-controllers-and-joint-trajectory-controllers),The two robots are spawned at start and a bash script load and test the controllers.

## changes
Changes are briefly described here.
### gz_ros2_control
Add namespaces in 'ign_ros2_control_plugin' and test that the 2 robots controllers are in different namespaces /robot1 
and /robot2.
```bash
# first terminal
colcon build && source install/setup.bash && ros2 launch simple_test simple_diff_drive_robot1.launch.py
# second terminal
source install/setup.bash && ros2 launch simple_test simple_diff_drive_robot2.launch.py
# third terminal
rqt_graph
```
The execution of rqt_graph should give a graph with the  namespaces /robot1 and /robot2 with a controller manager per robot:  
![controller_managers_namespaces](/simple_test/resource/controller_managers_with_namespaces.png?raw=true "controller managers in robot namespaces")

### ros2_control
Now we have to spawn the controllers with the same namespace of their controller managers. A new constructor allowing namespaces is added to 'controller_interface'. In 'controller_manager' store the namespace in a class variable and add a new load_control() function that takes the namespace as parameter. 

### ros2_controllers
The idea is to leave the controllers unchanged, so we can use them is the same way with and without namespaces. Note that this has just been tested on 'velocity_controller' and 'joint_trajectory_controller'.
Minor change has been made in 'joint_trajectory_controller' to add the namespace on two topics :
- /joint_trajectory  (to get the commands)
- /state (to publish the states)

### known issues
#### cannot unload controllers
ROS2 control CLI does not allow for unloading a controller. 
```bash 
# showing controllers works :
ros2 control list_controllers -c /robot1/controller_manager
# gives :
velocity_controller [velocity_controllers/JointGroupVelocityController] active
# but unload does not work ! 
ros2 control unload_controller -c /robot1/controller_manager velocity_controller
```
#### joint_state_broadcaster not tested
joint_state_broadcaster has been replaced with joint_state_publisher, the later accepting easily namespaces.
The use of joint_state_broadcaster has therefore not been tested.

## test namespaces on velocity controllers
Elements are launched separately for debug. Robot1 is spawned first in an empty world, then Robot2 is spawned. The controller managers are started during the spawn of the robots using the <gazebo> tag in URDF files. The controllers (velocity) are started using the spawner.py script of ROS2 control. To test it different velocity commands are published to the two robots. 
```bash
# first terminal
colcon build && source install/setup.bash && ros2 launch simple_test simple_diff_drive_robot1.launch.py
# second terminal
source install/setup.bash && ros2 launch simple_test simple_diff_drive_robot2.launch.py
# third terminal
rqt_graph
# fourth terminal : manually spawn velocity controllers, first on robot1
source install/setup.bash && ros2 run controller_manager spawner.py -c /robot1/controller_manager -t velocity_controllers/JointGroupVelocityController -p simple_test/config/robot_controllers_robot1.yaml  velocity_controller
# then on robot2
source install/setup.bash && ros2 run controller_manager spawner.py -c /robot2/controller_manager -t velocity_controllers/JointGroupVelocityController -p simple_test/config/robot_controllers_robot2.yaml  velocity_controller
# robots can now be controlled via namespaces, in place turn of robot1
ros2 topic pub --once /robot1/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [2,-2]}"
# in place turn of robot2 at half the speed of robot1 and in the opposite direction
ros2 topic pub --once /robot2/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [-1,1]}"
```
All these commands can be executed with a single launch file : simple_diff_drive_two_robots.launch.py
```bash
ros2 launch simple_test simple_diff_drive_two_robots.launch.py
```

rqt_graph shows that the controllers are in each robot namespaces  :  
![controller_managers_namespaces](/simple_test/resource/controllers_with_namespaces.png?raw=true "controllers in robot namespaces")

if **--once** is removed in the publish command, all the nodes and topics can be shown by rqt_graph :
![publish_velocity_commands_with_namespace](/simple_test/resource/publish_velocity_commands_with_namespace.png?raw=true "separate velocity control on the 2 robots")

<center>
<img src="/simple_test/resource/two_robots_velocity_controllers_with_namespaces.gif" width="400">
</center>

## test namespaces on velocity controllers and joint trajectory controllers

### trajectory
A turret has been added to the robot and the orientation (angular position) of the turret will be controlled using a joint trajectory controller to make the following "wiper" motion :
- t=0s , angle=0° 
- t=5s , angle=-45°
- t=15s , angle=+45°
- t=20s , angle=0° 

### test
The common parts of the robot are now defined by a xacro macro **simple_diff_drive_robot_with_turret.urdf.xacro**. 
The two robots are defined by **simple_diff_drive_robot1_with_turret.urdf** and **simple_diff_drive_robot2_with_turret.urdf** in **model** folder.
The parameters of the controllers are in yaml files **robot_controllers_robot1_with_turret.yaml** and **robot_controllers_robot2_with_turret.yaml** in **config** folder.
As before robot1 has namespace /robot1 and robot2 has namespace /robot2.
```bash
# first terminal, start gazebo and the two robots
colcon build && source install/setup.bash && ros2 launch simple_test simple_diff_drive_two_robots_with_turret.launch.py
# second terminal , load and test the controllers
source install/setup.bash && source simple_test/scripts/load_n_test_all_controllers.bash
```
The result is shown on the video below :
<center>
<img src="/simple_test/resource/ign_ros2_both_controllers.gif" width="400">
</center>

### plot turret angular position for both robots
The simple_test node read the state of the joints and publish the actual and desired position if the **TurretPan** joint.
```bash
# third terminal, run simple_test node
ros2 run simple_test simple_test --ros-args --params-file simple_test/config/simple_test.yaml
# fourth terminal , rqt_plot the desired and actual values
ros2 run rqt_plot rqt_plot /robot1/turret_actual_position/data /robot2/turret_actual_position/data /robot1/turret_desired_position/data /robot2/turret_desired_position/data
# in the second terminal , test again the controllers (load skipped)
source install/setup.bash && source simple_test/scripts/load_n_test_all_controllers.bash
```
The plots of the results are below, desired and actual are similar (perfect controller !)
<center>
<img src="/simple_test/resource/turret_pan_joint_trajectory.png" width="600">
</center>

The complete graph shows how **simple_test** interacts with the robots to extract actual and desired values for the **TurretPan** joint :

<center>
<img src="/simple_test/resource/rqt_graph_simple_test.png" width="600">
</center>
