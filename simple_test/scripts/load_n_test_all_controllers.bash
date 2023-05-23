# assumes that the following commands have been executed before :
#  source install/setup.bash
#  ros2 launch simple_test simple_diff_drive_two_robots_with_turret.launch.py
robot1="robot1"
namespace1="/${robot1}"
robot2="robot2"
namespace2="/${robot2}"
# spawn the controllers (velocity and joint_trajectory) on both robots (if not already done)
topic_name="${namespace1}/velocity_controller/commands"
ros2 topic info $topic_name > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "Topic $topic_name exists. Controllers seems to be loaded (spawned)"
else
    ros2 run controller_manager spawner.py -c ${namespace1}/controller_manager \
        -t velocity_controllers/JointGroupVelocityController -p simple_test/config/robot_controllers_${robot1}_with_turret.yaml  velocity_controller 
    ros2 run controller_manager spawner.py -c ${namespace2}/controller_manager \
        -t velocity_controllers/JointGroupVelocityController -p simple_test/config/robot_controllers_${robot2}_with_turret.yaml  velocity_controller 
    ros2 run controller_manager spawner.py -c ${namespace1}/controller_manager \
        -t joint_trajectory_controller/JointTrajectoryController -p simple_test/config/robot_controllers_${robot1}_with_turret.yaml  joint_trajectory_controller 
    ros2 run controller_manager spawner.py -c ${namespace2}/controller_manager \
        -t joint_trajectory_controller/JointTrajectoryController -p simple_test/config/robot_controllers_${robot2}_with_turret.yaml  joint_trajectory_controller
fi
# make the two robots turning in place in opposite direction with velocity controller
ros2 topic pub --once ${namespace1}/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [0.25,-0.25]}" &
ros2 topic pub --once ${namespace2}/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [-0.5,0.5]}" &
sleep 2
# make the turret of robot1 changing orientation (wiper motion from 0 to -pi/4 to pi/4, back at 0)
ros2 topic pub --once ${namespace1}/joint_trajectory_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
  "{joint_names: [TurretPan], points: [{positions: [0.0],velocities:[0.0]}, 
                                       {positions:[0.79],velocities:[0.25],time_from_start: {sec: 5,nanosec: 1}},
                                       {positions:[-0.79],velocities:[-0.25],time_from_start: {sec: 15,nanosec: 1}},
                                       {positions:[0.0],velocities:[0.25],time_from_start: {sec: 20,nanosec: 1}}]}" &
# same for robot2 in opposite direction
ros2 topic pub --once ${namespace2}/joint_trajectory_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
  "{joint_names: [TurretPan], points: [{positions: [0.0],velocities:[0.0]}, 
                                       {positions:[-0.79],velocities:[-0.25],time_from_start: {sec: 5,nanosec: 1}},
                                       {positions:[0.79],velocities:[0.25],time_from_start: {sec: 15,nanosec: 1}},
                                       {positions:[0.0],velocities:[-0.25],time_from_start: {sec: 20,nanosec: 1}}]}" &
sleep 20
# stop rotation
ros2 topic pub --once ${namespace1}/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [0.0,0.0]}" 
ros2 topic pub --once ${namespace2}/velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [0.0,0.0]}"
sleep 5
