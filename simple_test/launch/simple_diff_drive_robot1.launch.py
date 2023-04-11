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
    robot_description_urdf = os.path.join(pkg_share,'simple_diff_drive_robot1.urdf')
    print (robot_description_urdf)
    
    # get robot description from URDF
    rob_descr = xacro.parse(open(robot_description_urdf))
    xacro.process_doc(rob_descr)   
    rob_descr_urdf_str = rob_descr.toxml()

    # Launch gazebo environment
    launch_gazebo = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [os.path.join(get_package_share_directory('ros_ign_gazebo'),
                              'launch', 'ign_gazebo.launch.py')]),
            #launch_arguments=[('ign_args', [' -r -v 4 empty.sdf'])]),
            # To spawn the MVP world
            launch_arguments=[('ign_args', [' -r -v 0 %s'%(empty_world_sdf)])])
    
    print ("spawn URDF ...")
    spawn_bot1 = Node(
    # Some Help on arguments : https://github.com/gazebosim/ros_gz/blob/ros2/ros_gz_sim/src/create.cpp
    package='ros_ign_gazebo',
    executable='create',
    output='screen',
    # namespace='/robot1',
    arguments=[ '-name', 'simple_diff_drive',
                '-string', rob_descr_urdf_str,
                '-allow_renaming', 'true',
                '-x', '0',
                '-y', '0',
                '-z', '0.15',
                '-R', '0.0',
                '-P', '0',
                '-Y', '0.0'],
    )    

    # 
    node_robot_state_publisher1 = Node(
        package='robot_state_publisher',
        namespace='/robot1',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': rob_descr.toxml()}],
        # remappings=[
        #     ('/robot_description', '/robot1/robot_description'),
        #     ('/joint_states' ,'/robot1/joint_states'),
        # ] 
    )

    node_joint_state_publisher1 = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        namespace='/robot1',
        #name='node_joint_state_publisher_dd_one',
        output='screen',
        parameters=[{'robot_description': rob_descr.toxml()}],     
        # remappings=[
        #     ('/robot_description', '/robot1/robot_description'),
        #     ('/joint_states' ,'/robot1/joint_states'),
        # ]    
    )

    load_joint_state_broadcaster1 = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '--set-state', 'start',
             'joint_state_broadcaster'],
        output='screen'
        # remappings=[
        #     ('/robot_description', '/robot1/robot_description'),
        #     ('/joint_states' ,'/robot1/joint_states')
        # ] 
    )

    load_joint_velocity_controller1 = ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', '-c', '/robot1/controller_manager' , '--set-state', 'start', 'velocity_controller'],
        output='screen'
    )

    # Launch Arguments
    launch_args = DeclareLaunchArgument(
        'use_sim_time',
        default_value=use_sim_time,
        description='If true, use simulated clock')

    launchDescriptionItems = [
        launch_gazebo, 
        spawn_bot1,
        node_robot_state_publisher1,
        node_joint_state_publisher1,      
        #load_joint_state_broadcaster1,  # not tested with namespaces use 'node_joint_state_publisher1' instead
        #load_joint_velocity_controller1,
        launch_args
    ]

    return LaunchDescription (launchDescriptionItems)