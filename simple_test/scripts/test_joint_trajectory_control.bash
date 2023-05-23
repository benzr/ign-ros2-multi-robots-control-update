# set namespace with script first parameter ($1) , default /robot1
if [ -z "$1" ]
  then
    namespace=/robot1
  else
    namespace=$1
fi
echo "namespace is ${namespace}"
ros2 topic pub --once ${namespace}/joint_trajectory_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory \
  "{joint_names: [TurretPan], points: [{positions: [0.0],velocities:[0.0]}, 
                                       {positions:[0.79],velocities:[0.1],time_from_start: {sec: 5,nanosec: 1}},
                                       {positions:[-0.79],velocities:[-0.1],time_from_start: {sec: 15,nanosec: 1}},
                                       {positions:[0.0],velocities:[0.1],time_from_start: {sec: 20,nanosec: 1}}]}"
