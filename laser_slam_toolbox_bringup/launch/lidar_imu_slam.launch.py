import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import EmitEvent
from launch.actions import RegisterEventHandler
from launch.actions import TimerAction
from launch.events.matchers import matches_action
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import LifecycleNode
from launch_ros.actions import Node
from launch_ros.event_handlers import OnStateTransition
from launch_ros.events.lifecycle import ChangeState
from lifecycle_msgs.msg import Transition


def generate_launch_description():
    package_share = get_package_share_directory('laser_slam_toolbox_bringup')

    use_sim_time = LaunchConfiguration('use_sim_time')
    scan_topic = LaunchConfiguration('scan_topic')
    imu_raw_topic = LaunchConfiguration('imu_raw_topic')
    imu_filtered_topic = LaunchConfiguration('imu_filtered_topic')
    laser_frame = LaunchConfiguration('laser_frame')
    imu_frame = LaunchConfiguration('imu_frame')
    map_frame = LaunchConfiguration('map_frame')
    odom_frame = LaunchConfiguration('odom_frame')
    base_frame = LaunchConfiguration('base_frame')
    slam_params_file = LaunchConfiguration('slam_params_file')
    imu_filter_params_file = LaunchConfiguration('imu_filter_params_file')
    ekf_params_file = LaunchConfiguration('ekf_params_file')
    base_to_laser_x = LaunchConfiguration('base_to_laser_x')
    base_to_laser_y = LaunchConfiguration('base_to_laser_y')
    base_to_laser_z = LaunchConfiguration('base_to_laser_z')
    base_to_laser_roll = LaunchConfiguration('base_to_laser_roll')
    base_to_laser_pitch = LaunchConfiguration('base_to_laser_pitch')
    base_to_laser_yaw = LaunchConfiguration('base_to_laser_yaw')
    base_to_imu_x = LaunchConfiguration('base_to_imu_x')
    base_to_imu_y = LaunchConfiguration('base_to_imu_y')
    base_to_imu_z = LaunchConfiguration('base_to_imu_z')
    base_to_imu_roll = LaunchConfiguration('base_to_imu_roll')
    base_to_imu_pitch = LaunchConfiguration('base_to_imu_pitch')
    base_to_imu_yaw = LaunchConfiguration('base_to_imu_yaw')

    slam_toolbox_node = LifecycleNode(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        namespace='',
        output='screen',
        parameters=[
            slam_params_file,
            {
                'use_sim_time': use_sim_time,
                'scan_topic': scan_topic,
                'map_frame': map_frame,
                'odom_frame': odom_frame,
                'base_frame': base_frame,
            },
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('scan_topic', default_value='/scan'),
        DeclareLaunchArgument('imu_raw_topic', default_value='/imu/data_raw'),
        DeclareLaunchArgument('imu_filtered_topic', default_value='/imu/data'),
        DeclareLaunchArgument('laser_frame', default_value='laser'),
        DeclareLaunchArgument('imu_frame', default_value='imu_link'),
        DeclareLaunchArgument('map_frame', default_value='map'),
        DeclareLaunchArgument('odom_frame', default_value='odom'),
        DeclareLaunchArgument('base_frame', default_value='base_link'),
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=os.path.join(package_share, 'config', 'laser_only_slam.yaml'),
        ),
        DeclareLaunchArgument(
            'imu_filter_params_file',
            default_value=os.path.join(package_share, 'config', 'imu_filter_mpu6050.yaml'),
        ),
        DeclareLaunchArgument(
            'ekf_params_file',
            default_value=os.path.join(package_share, 'config', 'ekf_mpu6050.yaml'),
        ),
        DeclareLaunchArgument('base_to_laser_x', default_value='0.0'),
        DeclareLaunchArgument('base_to_laser_y', default_value='0.0'),
        DeclareLaunchArgument('base_to_laser_z', default_value='0.0'),
        DeclareLaunchArgument('base_to_laser_roll', default_value='0.0'),
        DeclareLaunchArgument('base_to_laser_pitch', default_value='0.0'),
        DeclareLaunchArgument('base_to_laser_yaw', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_x', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_y', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_z', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_roll', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_pitch', default_value='0.0'),
        DeclareLaunchArgument('base_to_imu_yaw', default_value='0.0'),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_link_to_laser_tf',
            output='screen',
            arguments=[
                '--x', base_to_laser_x,
                '--y', base_to_laser_y,
                '--z', base_to_laser_z,
                '--roll', base_to_laser_roll,
                '--pitch', base_to_laser_pitch,
                '--yaw', base_to_laser_yaw,
                '--frame-id', base_frame,
                '--child-frame-id', laser_frame,
            ],
            parameters=[{'use_sim_time': use_sim_time}],
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_link_to_imu_tf',
            output='screen',
            arguments=[
                '--x', base_to_imu_x,
                '--y', base_to_imu_y,
                '--z', base_to_imu_z,
                '--roll', base_to_imu_roll,
                '--pitch', base_to_imu_pitch,
                '--yaw', base_to_imu_yaw,
                '--frame-id', base_frame,
                '--child-frame-id', imu_frame,
            ],
            parameters=[{'use_sim_time': use_sim_time}],
        ),
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[
                imu_filter_params_file,
                {'use_sim_time': use_sim_time},
            ],
            remappings=[
                ('imu/data_raw', imu_raw_topic),
                ('imu/data', imu_filtered_topic),
            ],
        ),
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[
                ekf_params_file,
                {
                    'use_sim_time': use_sim_time,
                    'map_frame': map_frame,
                    'odom_frame': odom_frame,
                    'base_link_frame': base_frame,
                    'world_frame': odom_frame,
                },
            ],
            remappings=[
                ('/imu/data', imu_filtered_topic),
                ('odometry/filtered', '/odometry/filtered'),
            ],
        ),
        slam_toolbox_node,
        TimerAction(
            period=2.0,
            actions=[
                EmitEvent(
                    event=ChangeState(
                        lifecycle_node_matcher=matches_action(slam_toolbox_node),
                        transition_id=Transition.TRANSITION_CONFIGURE,
                    )
                )
            ],
        ),
        RegisterEventHandler(
            OnStateTransition(
                target_lifecycle_node=slam_toolbox_node,
                goal_state='inactive',
                entities=[
                    EmitEvent(
                        event=ChangeState(
                            lifecycle_node_matcher=matches_action(slam_toolbox_node),
                            transition_id=Transition.TRANSITION_ACTIVATE,
                        )
                    )
                ],
            )
        ),
    ])
