import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():

    # the robot name matching the name in the urdf file
    robotName = 'diff_bot'      
    
    # then the name of the package
    namePackage = 'uni_bot'

    # relative path to the urdf file
    modelFileRelativePath = 'urdf/robot.urdf'

    # Absolute path to the model
    pathModelFile = os.path.join(get_package_share_directory(namePackage), modelFileRelativePath)

    # get the robot description from the mode file
    with open(pathModelFile, 'r') as infp:
        robotDescription = infp.read()

    # Launch file from the ros_gz_sim package
    gazebo_rosPackageLaunch = PythonLaunchDescriptionSource (
        os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
    )

    gazeboLaunch = IncludeLaunchDescription(
        gazebo_rosPackageLaunch,
        launch_arguments=[('gz_args', '-r -v 4 empty.sdf')]
    )

    # gazebo Node, responsible for spawning the robot into the gazebo simulator
    spawnModelNodeGazebo = Node (
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', robotName,
            '-topic', 'robot_description'
        ],
        output='screen'
    )

    # the robot state publisher node, for communicating with the spawn
    nodeRobotStatePublisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robotDescription, 'use_sim_time': True}]
    )

    # The bridge setup so we can control the robot
    bridge_params = os.path.join(
        get_package_share_directory(namePackage), 'config', 'bridge_parameters.yaml'
    )

    # pass bridge parameters properly
    start_gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': bridge_params}],
        output='screen'
    )

    # Create a launch description object
    LaunchDescriptionObject = LaunchDescription()

    LaunchDescriptionObject.add_action(gazeboLaunch)
    LaunchDescriptionObject.add_action(spawnModelNodeGazebo)
    LaunchDescriptionObject.add_action(nodeRobotStatePublisher)
    LaunchDescriptionObject.add_action(start_gazebo_ros_bridge_cmd)

    return LaunchDescriptionObject