#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class VisionFollower(Node):
    def __init__(self):
        super().__init__('vision_follower')
        self.bridge = CvBridge()
        # Подписываемся на топик RGB с камеры OAK-D Lite
        self.subscription = self.create_subscription(
            Image,
            '/oak/rgb/image_raw',   # имя топика (проверьте, что оно совпадает)
            self.image_callback,
            10)
        self.subscription  # предотвращаем удаление подписки
        self.get_logger().info('Vision follower node started!')

    def image_callback(self, msg):
        try:
            # Конвертируем ROS Image в OpenCV (BGR формат)
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().error(f'Conversion error: {e}')
            return

        # ----- Обработка изображения: поиск синего объекта -----
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
        # Диапазон синего цвета (может потребоваться настройка)
        lower_blue = np.array([100, 150, 50])
        upper_blue = np.array([140, 255, 255])
        mask = cv2.inRange(hsv, lower_blue, upper_blue)

        # Находим моменты (центр масс) объекта
        moments = cv2.moments(mask)
        if moments['m00'] > 0:
            cx = int(moments['m10'] / moments['m00'])
            cy = int(moments['m01'] / moments['m00'])
            h, w, _ = cv_image.shape
            # Вычисляем отклонение от центра изображения
            error_x = cx - w // 2
            error_y = cy - h // 2
            self.get_logger().info(f'Object center: ({cx}, {cy}), error_x={error_x}, error_y={error_y}')
            # Здесь позже добавим отправку команд манипулятору
        else:
            self.get_logger().info('No blue object detected')

        # Для отладки показываем изображение с рамкой
        # (это работает только если вы запускаете на компьютере с GUI)
        cv2.imshow('Camera view', cv_image)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = VisionFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
