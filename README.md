# ROS 2 Jazzy and MoveIt 2 course workspace

This workspace contains the seven ROS packages from the final course snapshot under `src/`.

Use Ubuntu 24.04 (ARM64 or AMD64) with ROS 2 Jazzy. On macOS, run these commands inside an Ubuntu 24.04 VM with this repository cloned or mounted there. For RViz, use the VM’s graphical desktop and a working OpenGL renderer. Headless bringup is available with `rviz:=false`.

## Dependencies and build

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
