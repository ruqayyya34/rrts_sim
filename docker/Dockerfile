FROM osrf/ros:jazzy-desktop-full

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    ros-jazzy-ros-gz \
    ros-jazzy-navigation2 \
    ros-jazzy-nav2-bringup \
    ros-jazzy-slam-toolbox \
    ros-jazzy-robot-localization \
    python3-colcon-common-extensions \
    python3-rosdep \
    git \
    nano \
    && rm -rf /var/lib/apt/lists/*

ARG USERNAME=rosdev
ARG USER_UID=1000
ARG USER_GID=1000

RUN EXISTING_USER=$(getent passwd ${USER_UID} | cut -d: -f1) && \
    if [ -z "$EXISTING_USER" ]; then \
        useradd --uid ${USER_UID} --create-home --shell /bin/bash ${USERNAME}; \
    elif [ "$EXISTING_USER" != "${USERNAME}" ]; then \
        usermod -l ${USERNAME} "$EXISTING_USER"; \
    fi && \
    EXISTING_GROUP=$(getent group ${USER_GID} | cut -d: -f1) && \
    if [ -z "$EXISTING_GROUP" ]; then \
        groupadd --gid ${USER_GID} ${USERNAME}; \
    fi && \
    usermod -g ${USER_GID} ${USERNAME}
RUN mkdir -p /home/${USERNAME} && touch /home/${USERNAME}/.bashrc && echo 'source /opt/ros/jazzy/setup.bash' >> /home/${USERNAME}/.bashrc && chown -R ${USERNAME}:$(id -gn ${USERNAME}) /home/${USERNAME}

USER ${USERNAME}
WORKDIR /workspace

CMD ["/bin/bash"]
