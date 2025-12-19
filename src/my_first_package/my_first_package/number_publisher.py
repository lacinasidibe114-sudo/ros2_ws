#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32

class NumberPublisher(Node):
    def __init__(self):
        super().__init__('number_publisher')
        self.publisher_ = self.create_publisher(Int32, 'numbers', 10)
        self.timer = self.create_timer(1.0, self.publish_number)
        self.i = 0
        self.get_logger().info('Number publisher started')

    def publish_number(self):
        msg = Int32()
        msg.data = self.i
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing number: {msg.data}')
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    node = NumberPublisher()
    rclpy.spin(node)

if __name__ == '__main__':
    main()