import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg_name = 'my_robot_controller'
    
    # Chemins
    slam_config_path = PathJoinSubstitution([
        FindPackageShare(pkg_name),
        'config',
        'slam_config.yaml'
    ])
    
    rviz_config_path = PathJoinSubstitution([
        FindPackageShare(pkg_name),
        'config',
        'minimal_slam.rviz'
    ])
    
    urdf_path = PathJoinSubstitution([
        FindPackageShare(pkg_name),
        'description',
        'robot.urdf.xacro'
    ])

    # 1. Launch SLAM Toolbox
    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[slam_config_path],
        remappings=[
            ('/scan', '/scan'),
            ('/tf', 'tf'),
            ('/tf_static', 'tf_static')
        ]
    )

    # 2. Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': f"xacro {urdf_path}",
            'use_sim_time': True
        }]
    )

    # 3. RViz avec configuration minimale
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        slam_node,
        robot_state_publisher,
        rviz_node
    ])