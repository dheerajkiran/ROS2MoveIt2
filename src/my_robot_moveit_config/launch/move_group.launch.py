from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_move_group_launch


def launch_move_group(context):
    use_mock_component = LaunchConfiguration("use_mock_component").perform(context)
    config = (
        MoveItConfigsBuilder("my_robot", package_name="my_robot_moveit_config")
        .robot_description(mappings={"use_mock_component": use_mock_component})
        .to_moveit_configs()
    )
    return generate_move_group_launch(config).entities


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("use_mock_component", default_value="true"),
        OpaqueFunction(function=launch_move_group),
    ])
