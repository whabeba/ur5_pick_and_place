cmake_minimum_required(VERSION 3.0.2)
project(simple_arm)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  sensor_msgs
  geometry_msgs
  cv_bridge
  image_transport
  tf
)

catkin_package()

include_directories(
  ${catkin_INCLUDE_DIRS}
)

install(DIRECTORY launch config urdf worlds
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)

install(PROGRAMS
  scripts/vision_node.py
  scripts/task_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
