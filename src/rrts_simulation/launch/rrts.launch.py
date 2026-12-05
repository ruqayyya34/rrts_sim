#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    # --------------------------------------------------
    # 1. Locate package directories
    # --------------------------------------------------

    simulation_share = get_package_share_directory(
        'rrts_simulation'
    )

    description_share = get_package_share_directory(
        'rrts_description'
    )

    gazebo_share = get_package_share_directory(
        'ros_gz_sim'
    )

    # --------------------------------------------------
    # 2. Locate the hospital world
    # --------------------------------------------------

    world_path = os.path.join(
        simulation_share,
        'worlds',
        'hospital_world.sdf'
    )

    # --------------------------------------------------
    # 3. Locate the robot Xacro file
    # --------------------------------------------------

    robot_xacro = os.path.join(
        description_share,
        'urdf',
        'rrts.urdf.xacro'
    )

    robot_description = ParameterValue(
        Command([
            'xacro ',
            robot_xacro
        ]),
        value_type=str
    )

    # --------------------------------------------------
    # 4. Start Gazebo with the hospital world
    # --------------------------------------------------

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                gazebo_share,
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': [
                '-r -v 4 ',
                world_path
            ]
        }.items()
    )

    # --------------------------------------------------
    # 5. Publish the robot description for RViz
    # --------------------------------------------------

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='rrts_robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': robot_description
            }
        ]
    )

    # --------------------------------------------------
    # 6. Publish simulated time from Gazebo to ROS 2
    # --------------------------------------------------

    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rrts_clock_bridge',
        output='screen',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'
        ]
    )

    # --------------------------------------------------
    # 7. Bridge robot velocity commands from ROS 2 to Gazebo
    # --------------------------------------------------

    cmd_vel_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rrts_cmd_vel_bridge',
        output='screen',
        arguments=[
            '/model/rrts/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'
        ]
    )

    # --------------------------------------------------
    # 7. Bridge LiDAR scans from Gazebo to ROS 2
    # --------------------------------------------------

    lidar_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rrts_lidar_bridge',
        output='screen',
        arguments=[
            '/rrts/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan'
        ],
        remappings=[
            ('/rrts/scan', '/scan')
        ]
    )

    # --------------------------------------------------
    # 7. Start RViz
    # --------------------------------------------------

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rrts_rviz',
        output='screen',
        arguments=['-d', os.path.expanduser(
            '~/rrts_ws/src/rrts_description/rviz/rrts.rviz'
        )],
        parameters=[
            {
                'use_sim_time': True
            }
        ]
    )

    # --------------------------------------------------
    # 8. Start keyboard arrow control
    # --------------------------------------------------

    arrow_teleop = Node(
        package='rrts_teleop',
        executable='arrow_teleop',
        name='rrts_arrow_teleop',
        output='screen'
    )

    # --------------------------------------------------
    # 9. Return all launch actions
    # --------------------------------------------------

    joint_state_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rrts_joint_state_bridge',
        arguments=[
            '/joint_state@sensor_msgs/msg/JointState[gz.msgs.Model'
        ],
        remappings=[
            ('/joint_state', '/joint_states')
        ],
        output='screen',
    )

    return LaunchDescription([
        joint_state_bridge,
        gazebo_launch,
        clock_bridge,
        cmd_vel_bridge,
        lidar_bridge,
        robot_state_publisher,
        rviz,
        arrow_teleop,
    ])