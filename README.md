# Six-axis robotic arm with ROS 2 and MoveIt 2

Plan and execute motions for a six-axis robotic arm with a gripper. The workspace models the robot in URDF/Xacro, uses MoveIt 2 for collision-aware planning, and executes trajectories through ros2_control. The default launch runs entirely on mock hardware, so you can explore the robot in RViz or send commands from ROS 2 topics without a physical arm.

## What you can do

- Plan to named poses or inspect the robot and its coordinate frames in RViz.
- Send joint, Cartesian pose, and gripper goals through the C++ or Python commander. The C++ commander also supports Cartesian waypoint interpolation.
- Run the same MoveIt and controller stack headlessly, or select the course’s two-motor Dynamixel hardware interface.

## Technology stack

| Layer | Technology |
| --- | --- |
| Platform and communication | Ubuntu 24.04, ROS 2 Jazzy, DDS with Cyclone DDS used for validation |
| Robot model and frames | URDF, Xacro, TF2, robot_state_publisher |
| Motion planning and visualization | MoveIt 2, OMPL, RViz 2 |
| Trajectory execution | ros2_control, joint trajectory controllers, mock GenericSystem |
| Command interfaces | C++ with MoveGroupInterface, Python with MoveItPy, ROS 2 messages |
| Build and hardware | colcon, ament, CMake, Dynamixel SDK for the optional XL330 interface |

## Workspace layout

| Package | Role |
| --- | --- |
| `my_robot_description` | Arm and gripper model, collision geometry, and standalone joint-slider viewer |
| `my_robot_moveit_config` | Planning groups, named states, kinematics, joint limits, and MoveIt controller mappings |
| `my_robot_bringup` | Launches the state publisher, controllers, MoveIt, and RViz |
| `my_robot_commander_cpp` and `my_robot_commander_py` | Accept motion and gripper commands over ROS 2 topics |
| `my_robot_interfaces` | Defines the shared `PoseCommand` message |
| `my_robot_hardware` | Optional ros2_control plugin for the course’s Dynamixel XL330 setup |

## Dependencies and build

Use Ubuntu 24.04 with ROS 2 Jazzy on ARM64 or AMD64. On macOS, use an Ubuntu 24.04 VM. RViz needs a graphical desktop and working OpenGL.

On a fresh Ubuntu system, set up UTF-8, Universe and the ROS package repository using the [official Jazzy Debian package instructions](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html). Then, from the repository root:

```bash
sudo apt update
sudo apt install ros-dev-tools ros-jazzy-desktop ros-jazzy-moveit \
  ros-jazzy-controller-manager ros-jazzy-ros2-controllers \
  ros-jazzy-dynamixel-sdk ros-jazzy-moveit-py ros-jazzy-tf-transformations \
  ros-jazzy-rmw-cyclonedds-cpp

source /opt/ros/jazzy/setup.bash
# Run once per machine if /etc/ros/rosdep/sources.list.d/20-default.list is absent.
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
colcon build --base-paths src
source install/setup.bash
```

Source `/opt/ros/jazzy/setup.bash` and the workspace’s `install/setup.bash` in each new terminal. Keep ROS domain and middleware settings consistent across terminals.

## Mock hardware and MoveIt

```bash
ros2 launch my_robot_bringup my_robot.launch.xml
# For a headless run, append: rviz:=false
```

Bringup starts the state publisher, ros2_control with mock arm and gripper, the three controllers, MoveIt’s `move_group`, and optionally RViz. In RViz, use **MotionPlanning → Planning**, select the `arm` group, and try a named goal such as `pose_1`. Use **Plan** before **Execute**.

In a second sourced terminal, verify the mock controllers and joint feedback:

```bash
ros2 service call /controller_manager/list_hardware_components controller_manager_msgs/srv/ListHardwareComponents '{}'
ros2 service call /controller_manager/list_controllers controller_manager_msgs/srv/ListControllers '{}'
ros2 topic echo /joint_states --once
```

For the description-only view with joint sliders, run this in a separate session from bringup:

```bash
ros2 launch my_robot_description display.launch.xml
```

## Commander examples

With mock bringup running, start either commander in a second sourced terminal:

```bash
ros2 run my_robot_commander_cpp commander
# Or use the Python MoveItPy implementation:
ros2 run my_robot_commander_py commander
```

Publish a joint goal or gripper command from a third sourced terminal:

```bash
ros2 topic pub --once /joint_command example_interfaces/msg/Float64MultiArray \
  '{data: [0.2, 0.2, 0.2, 0.0, 0.0, 0.0]}'
ros2 topic pub --once /open_gripper example_interfaces/msg/Bool '{data: true}'
ros2 topic pub --once /pose_command my_robot_interfaces/msg/PoseCommand \
  '{x: 0.0, y: -0.7, z: 0.4, roll: 3.14, pitch: 0.0, yaw: 0.0, cartesian_path: false}'
```

Joint goals are in radians. Pose positions are in meters in `base_link`, with roll, pitch, and yaw in radians. The C++ commander also supports `cartesian_path: true`.

## Course hardware option

```bash
ros2 launch my_robot_bringup my_robot.launch.xml use_mock_component:=false
```

This selects the instructor’s XL330 arm plugin. The course plugin controls only the two physical motors for `joint1` and `joint2`; joints 3–6 and the gripper are simulated. Before using this mode, check the serial device and motor IDs in `src/my_robot_description/urdf/my_robot.ros2_control.xacro` (defaults `/dev/ttyACM0`, IDs `10` and `20`), ensure your user has serial-device access, and rebuild after any changes. The generated MoveIt warehouse launch is optional and requires a separately provisioned MongoDB backend.

## Validation

On Ubuntu 24.04 ARM64, all seven packages passed a clean colcon build. Both mock hardware components and all three controllers activated. OMPL returned a trajectory, and both commanders moved the mock arm to requested joint positions. RViz loaded the model and its MotionPlanning panel. The real-hardware configuration was checked for plugin selection. Physical motor operation was outside the validation run.

This project recreates the *ROS 2 MoveIt 2 – Control a Robotic Arm* course workspace.
