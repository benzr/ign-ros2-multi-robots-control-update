import os

from ament_index_python.packages import get_package_share_directory


from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node

import xacro


def generate_launch_description():
    
    # Launch Arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default=True)

    pkg_share = FindPackageShare(package='simple_diff_drive').find('simple_diff_drive')
    empty_world_sdf = os.path.join(pkg_share,'empty.sdf')
    print (empty_world_sdf)
    robot_clone_description_urdf = os.path.join(pkg_share,'simple_diff_drive_robot2.urdf')
    print (robot_clone_description_urdf)

    # get robot description from URDF
    robcl_descr = xacro.parse(open(robot_clone_description_urdf))
    xacro.process_doc(robcl_descr)   
    robcl_descr_urdf_str = robcl_descr.toxml()

    # print (rob_descr_urdf_str)
    # print ("----------------------------------------")
    # print (rob_descr_sdf_str)
    # print ("----------------------------------------")


    # Launch gazebo environment
    launch_gazebo = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [os.path.join(get_package_share_directory('ros_ign_gazebo'),
                              'launch', 'ign_gazebo.launch.py')]),
            #launch_arguments=[('ign_args', [' -r -v 4 empty.sdf'])]),
            # To spawn the MVP world
            launch_arguments=[('ign_args', [' -r -v 0 %s'%(empty_world_sdf)])])
    

    spawn_botcl1 = Node(
    # Some Help on arguments : https://github.com/gazebosim/ros_gz/blob/ros2/ros_gz_sim/src/create.cpp
    package='ros_ign_gazebo',
    executable='create',
    output='screen',
    # namespace='/robot2',
    arguments=[ '-name', 'simple_diff_drive_clone',
                '-string', robcl_descr_urdf_str,
                '-allow_renaming', 'true',
                '-x', '0.0',
                '-y', '1.0',
                '-z', '0.15',
                '-R', '0.0',
                '-P', '0',
                '-Y', '0.0'],
    )  

    node_robot_state_publisher2 = Node(
        package='robot_state_publisher',
        #name = "robot_clone_state_publisher" ,
        namespace='/robot2',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robcl_descr.toxml()}],
        # remappings=[
        #     ('/robot_description', '/robot2/robot_description'),
        #     ('/joint_states' ,'/robot2/joint_states'),
        # ] 
    )

    node_joint_state_publisher2 = Node(
        package='joint_state_publisher',
        #name = "joint_clone_state_publisher" ,
        executable='joint_state_publisher',
        namespace='/robot2',
        output='screen',
        parameters=[{'robot_description': robcl_descr.toxml()}],     
        # remappings=[
        #     ('/robot_description', '/robot2/robot_description'),
        #     ('/joint_states' ,'/robot2/joint_states'),
        # ]    
    )


    load_joint_velocity_controller2 = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '-c', '/robot2/controller_manager' , '--set-state', 'start', 'velocity_controller'],
        output='screen'
    )

    # Launch Arguments
    launch_args = DeclareLaunchArgument(
        'use_sim_time',
        default_value=use_sim_time,
        description='If true, use simulated clock')

    launchDescriptionItems = [
        #launch_gazebo, 
        spawn_botcl1,
        node_robot_state_publisher2,
        node_joint_state_publisher2,        
        #load_joint_velocity_controller2,
        launch_args
    ]

    return LaunchDescription (launchDescriptionItems)