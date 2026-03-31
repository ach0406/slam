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
    slam_params_file = LaunchConfiguration('slam_params_file')
    scan_topic = LaunchConfiguration('scan_topic')
    laser_frame = LaunchConfiguration('laser_frame')
    map_frame = LaunchConfiguration('map_frame')
    odom_frame = LaunchConfiguration('odom_frame')
    base_frame = LaunchConfiguration('base_frame')
    base_to_laser_x = LaunchConfiguration('base_to_laser_x')
    base_to_laser_y = LaunchConfiguration('base_to_laser_y')
    base_to_laser_z = LaunchConfiguration('base_to_laser_z')
    base_to_laser_roll = LaunchConfiguration('base_to_laser_roll')
    base_to_laser_pitch = LaunchConfiguration('base_to_laser_pitch')
    base_to_laser_yaw = LaunchConfiguration('base_to_laser_yaw')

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
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use the /clock topic if simulation time is enabled.',
        ),
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=os.path.join(package_share, 'config', 'laser_only_slam.yaml'),
            description='Full path to the slam_toolbox parameter file.',
        ),
        DeclareLaunchArgument(
            'scan_topic',
            default_value='/scan',
            description='LaserScan topic used by slam_toolbox.',
        ),
        DeclareLaunchArgument(
            'laser_frame',
            default_value='laser',
            description='Laser frame. In LiDAR-only mode this should match the scan frame_id.',
        ),
        DeclareLaunchArgument(
            'map_frame',
            default_value='map',
            description='Map frame name.',
        ),
        DeclareLaunchArgument(
            'odom_frame',
            default_value='base_link',
            description='Odometry frame. In LiDAR-only mode keep this equal to base_frame.',
        ),
        DeclareLaunchArgument(
            'base_frame',
            default_value='base_link',
            description='Robot base frame.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_x',
            default_value='0.0',
            description='Static TF x from base frame to laser frame in meters.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_y',
            default_value='0.0',
            description='Static TF y from base frame to laser frame in meters.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_z',
            default_value='0.0',
            description='Static TF z from base frame to laser frame in meters.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_roll',
            default_value='0.0',
            description='Static TF roll from base frame to laser frame in radians.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_pitch',
            default_value='0.0',
            description='Static TF pitch from base frame to laser frame in radians.',
        ),
        DeclareLaunchArgument(
            'base_to_laser_yaw',
            default_value='0.0',
            description='Static TF yaw from base frame to laser frame in radians.',
        ),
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
