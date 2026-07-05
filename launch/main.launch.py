# 我現在需要寫個launch幫我執
# 開啟搖桿拿資料放在/joy
# 1. ros2 run joy joy_node 
# 把/joy轉成/cmd_vel
# 2. ros2 run teleop_twist_joy teleop_node --ros-args --params-file ~/car_move/src/car_speed/config/joy.yaml
# 設定controller
# 3. ros2 run controller_manager ros2_control_node --ros-args --params-file ~/car_move/src/car_speed/config/controllers.yaml
# controller建立起來
# 4. ros2 run controller_manager spawner diff_drive_controller

#good

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution, LaunchConfiguration
from launch.actions import TimerAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare

import os

def generate_launch_description():
    # pkg = get_package_share_directory("car_speed")
    # os.environ["GZ_SIM_RESOURCE_PATH"] = pkg + ":" + os.path.join(pkg, "urdf")

    use_mock_hardware = LaunchConfiguration("use_mock_hardware")

    joy_yaml = os.path.join(
        get_package_share_directory('car_speed'),
        'config',
        'joy.yaml'
    )
    pkg_share = get_package_share_directory('car_speed')
    joy_yaml = os.path.join(pkg_share, 'config', 'joy.yaml')
    controller_yaml = os.path.join(pkg_share, 'config', 'controllers.yaml')

    robot_description = Command([
        'xacro ',
        os.path.join(pkg_share, 'urdf', 'max_robot.xacro')
    ])

    # robot_description = Command(
    #     [
    #         PathJoinSubstitution([FindExecutable(name="xacro")]),
    #         " ",
    #         PathJoinSubstitution(
    #             [FindPackageShare("ros2_control_demo_example_2"), "urdf", "diffbot.urdf.xacro"]
    #         ),
    #         " ",
    #         "use_mock_hardware:=",
    #         use_mock_hardware,
    #     ]
    # )

    # 1. joystick node (/joy)
    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        output='screen'
    )

    # 2. teleop (/joy -> /cmd_vel)
    teleop_node = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy_node',
        output='screen',
        parameters=[joy_yaml]
    )

    # 3. 發布urdf
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}]
    )

    # 4. 建立gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("ros_gz_sim"),
                "launch",
                "gz_sim.launch.py"
            )
        ),
        launch_arguments={
            "gz_args": "-r empty.sdf"  # 運行 empty world
        }.items()
    )

    # 5. 把模型放進去
    # spawn_entity_node = TimerAction(
    #     period=5.0,
    #     actions=[Node(
    #         package='ros_gz_sim',
    #         executable='create',
    #         # arguments=[
    #         #     '-file', os.path.join(pkg_share, 'xacro', 'robot.xacro'),
    #         #     '-name', 'quadruped_robot'
    #         # ],
    #         arguments=[
    #             '-topic', '/robot_description',
    #             '-name', 'quadruped_robot',
    #             '-allow_renaming', 'true'
    #         ],
    #         output='screen'
    #     )]
    # )


    # spawn_entity_node = TimerAction(
    #     period=5.0,
    #     actions=[Node(
    #         package='ros_gz_sim',
    #         executable='create',
    #         arguments=[
    #             '-file',
    #             os.path.join(pkg_share, 'urdf', 'max_robot.xacro'),
    #             '-name',
    #             'quadruped_robot'
    #         ],
    #         output='screen'
    #     )]
    # )

    # 6. ros2_control core
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        output='both',
        parameters=[controller_yaml],
        remappings=[
            ("~/robot_description", "/robot_description")
        ]
    )

    # 7
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
        ],
        output="screen",
    )
    

    # 8. controller spawner (diff drive)
    diff_drive_spawner = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=[
                    "diff_drive_controller",
                    "--controller-manager",
                    "/controller_manager",
                ],
                output='screen'
            )
        ]
    )

    return LaunchDescription([
        joy_node,
        teleop_node,
        robot_state_publisher,
        gazebo_launch,
        spawn_entity_node,

        # controller_manager,
        # joint_state_broadcaster_spawner,
        # diff_drive_spawner
    ])