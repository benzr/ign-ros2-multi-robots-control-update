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

    pkg_share = FindPackageShare(package='simple_test').find('simple_test')
    empty_world_sdf = os.path.join(pkg_share,'empty.sdf')
    print (empty_world_sdf)

    # robot1
    robot_description_urdf = os.path.join(pkg_share,'simple_diff_drive_robot1.urdf')
    print (robot_description_urdf)
    # get robot description from URDF
    rob_descr = xacro.parse(open(robot_description_urdf))
    xacro.process_doc(rob_descr)   
    rob_descr_urdf_str = rob_descr.toxml()

    # robot2
    robot_clone_description_urdf = os.path.join(pkg_share,'simple_diff_drive_robot2.urdf')
    print (robot_clone_description_urdf)
    # get robot description from URDF
    robcl_descr = xacro.parse(open(robot_clone_description_urdf))
    xacro.process_doc(robcl_descr)   
    robcl_descr_urdf_str = robcl_descr.toxml()

    # Launch gazebo environment
    launch_gazebo = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [os.path.join(get_package_share_directory('ros_ign_gazebo'),
                              'launch', 'ign_gazebo.launch.py')]),
            #launch_arguments=[('ign_args', [' -r -v 4 empty.sdf'])]),
            # To spawn the MVP world
            launch_arguments=[('ign_args', [' -r -v 0 %s'%(empty_world_sdf)])])
    
    spawn_bot1 = Node(
    package='ros_ign_gazebo',
    executable='create',
    output='screen',
    # namespace='/robot1',
    arguments=[ '-name', 'simple_diff_drive_robot1',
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
        output='screen',
        parameters=[{'robot_description': rob_descr.toxml()}],     
        # remappings=[
        #     ('/robot_description', '/robot1/robot_description'),
        #     ('/joint_states' ,'/robot1/joint_states'),
        # ]    
    )

    load_joint_velocity_controller1 = Node(
        package='controller_manager',
        executable='spawner.py',
        output='screen',  
        arguments=[ '-c', '/robot1/controller_manager',
                    '-t', 'velocity_controllers/JointGroupVelocityController',
                    '-p', 'simple_test/config/robot_controllers_robot1.yaml', 
                    'velocity_controller']
    ) 

    spawn_bot2 = Node(
    package='ros_ign_gazebo',
    executable='create',
    output='screen',
    # namespace='/robot2',
    arguments=[ '-name', 'simple_diff_drive_robot2',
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
        executable='joint_state_publisher',
        namespace='/robot2',
        output='screen',
        parameters=[{'robot_description': robcl_descr.toxml()}],     
        # remappings=[
        #     ('/robot_description', '/robot2/robot_description'),
        #     ('/joint_states' ,'/robot2/joint_states'),
        # ]    
    )

    load_joint_velocity_controller2 = Node(
        package='controller_manager',
        executable='spawner.py',
        output='screen',  
        arguments=[ '-c', '/robot2/controller_manager',
                    '-t', 'velocity_controllers/JointGroupVelocityController',
                    '-p', 'simple_test/config/robot_controllers_robot2.yaml', 
                    'velocity_controller']
    ) 

    # Event handler : velocity and trajectory controller exit
    event_handler_spawn_bot2 = RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=load_joint_velocity_controller1,
                on_exit=[spawn_bot2],
            )
        )
    # Event handler : velocity and trajectory controller exit
    event_handler_robot2_vel_ctrl = RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=spawn_bot2,
                on_exit=[load_joint_velocity_controller2],
            )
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
        load_joint_velocity_controller1,
        event_handler_spawn_bot2,    
        node_robot_state_publisher2,
        node_joint_state_publisher2,         
        event_handler_robot2_vel_ctrl,
        launch_args
    ]

    return LaunchDescription (launchDescriptionItems)