ROS 2 Jazzy + SO‑ARM100 + OAK‑D Lite — краткая инструкция
1. Установка ROS 2 Jazzy (Ubuntu 24.04)
bash

sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
sudo apt update
sudo apt install ros-jazzy-desktop ros-dev-tools
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
source ~/.bashrc

2. Симуляция SO‑ARM100 в RViz
Вариант А – установка из бинарных пакетов (рекомендуется)
bash

sudo apt install ros-jazzy-so-arm-100-hardware ros-jazzy-so-arm-100-moveit-config

Вариант Б – сборка из исходников (если нужны правки)
bash

mkdir -p ~/so_arm_ws/src && cd ~/so_arm_ws/src
git clone https://github.com/ros-physical-ai/ros2_so_arm.git
cd ~/so_arm_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash

Запуск симуляции в RViz
bash

ros2 launch so_arm_100_moveit_config demo.launch.py

После запуска откроется RViz с моделью манипулятора. Можно планировать траектории и двигать схватом.
3. Камера OAK‑D Lite – драйвер и запуск
Установка пакетов v3
bash

sudo apt update
sudo apt install ros-jazzy-depthai-ros-v3

Настройка USB‑прав (udev)
bash

echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="03e7", MODE="0666"' | sudo tee /etc/udev/rules.d/80-movidius.rules
sudo udevadm control --reload-rules && sudo udevadm trigger

После этого отключите и снова подключите камеру к USB.
Запуск драйвера с публикацией RGB и Depth
bash

ros2 launch depthai_ros_driver_v3 driver.launch.py \
  camera_model:=OAK-D-LITE \
  rgb_qos:=1 \
  rgb_resolution:=1080p \
  depth_qos:=1 \
  depth_resolution:=800p

Топики с изображениями появятся как /oak/rgb/image_raw и /oak/stereo/image_raw.
Проверка изображения

В другом терминале:
bash

ros2 topic hz /oak/rgb/image_raw          # частота кадров
export QT_QPA_PLATFORM=xcb
ros2 run rqt_image_view rqt_image_view    # выбрать /oak/rgb/image_raw

4. Полезные команды для ежедневной работы

    Остановить драйвер – нажмите Ctrl+C в терминале с запущенным launch‑файлом.

    Список всех топиков – ros2 topic list.

    Посмотреть параметры узла – ros2 param list /oak.

    Перезапустить камеру после отключения – просто повторите команду запуска из п.3.

5. Заметки по совместному запуску симуляции и камеры

Если вам нужно одновременно работать с симуляцией манипулятора и реальной камерой, запускайте их в разных терминалах. Никаких конфликтов не возникает.

Для интеграции (слежение камеры за объектом) вам потребуется написать собственный ROS‑узел, который будет подписываться на /oak/rgb/image_raw и отправлять команды в контроллер манипулятора (топики /so_arm100_controller/... или через MoveIt).

Удачной разработки!
Если что‑то пошло не так – проверьте подключение USB, перезагрузите udev-правила и убедитесь, что камера видна в lsusb | grep Luxonis.
