import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('drone_bringup')
    bridge_config = os.path.join(pkg_share, 'config', 'ros_gz_bridge.yaml')
    ekf_config = os.path.join(pkg_share, 'config', 'ekf.yaml')

    bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        parameters=[{'config_file': bridge_config}],
        output='screen',
    )

    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[ekf_config],
    )

    # IMU is rigidly mounted at base_link with no offset; robot_localization needs
    # this transform in the tree to accept imu0 measurements, since there is no
    # robot_state_publisher/URDF in this setup to provide it.
    imu_static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_imu',
        arguments=['0', '0', '0', '0', '0', '0',
                   'x500_lidar_0/base_link', 'x500_lidar_0/base_link/imu_sensor'],
    )

    return LaunchDescription([bridge_node, ekf_node, imu_static_tf])
