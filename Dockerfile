# Start with a Raspberry Pi compatible base image
FROM arm32v7/ubuntu:20.04

# Install the necessary dependencies
RUN apt-get update && apt-get install -y \
    software-properties-common \
    python3.9 \
    python3-pip \
    python3.9-dev \
    build-essential \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set up ROS 2 Humble
RUN apt-add-repository universe && \
    apt-get update && \
    apt-get install -y \
    ros-humble-desktop \
    ros-humble-ros-base \
    && rm -rf /var/lib/apt/lists/*

# Additional setups for Phi LLM support and BLE mesh networking stack
# This will depend on specific instructions for installation

# Set environment variables for ROS
ENV ROS_WS=/ros2_ws
RUN mkdir -p $ROS_WS/src
WORKDIR $ROS_WS

# Add specific commands to build and install Phi LLM and BLE mesh networking tools.

# Default command
CMD ["bash"]