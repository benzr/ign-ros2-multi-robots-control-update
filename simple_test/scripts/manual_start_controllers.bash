# set robot name with script first parameter ($1) , default /robot1
if [ -z "$1" ]
  then
    robotname=robot1
  else
    robotname=$1
fi
namespace=/${robotname}

ros2 run controller_manager spawner.py -c ${namespace}/controller_manager \
    -t velocity_controllers/JointGroupVelocityController -p simple_test/config/robot_controllers_${robotname}_with_turret.yaml  velocity_controller

ros2 run controller_manager spawner.py -c ${namespace}/controller_manager \
    -t joint_trajectory_controller/JointTrajectoryController -p simple_test/config/robot_controllers_${robotname}_with_turret.yaml  joint_trajectory_controller