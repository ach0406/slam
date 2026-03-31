cmake_minimum_required(VERSION 3.8)
project(laser_slam_toolbox_bringup)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY
    config
    launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
