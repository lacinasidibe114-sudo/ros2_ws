#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32

class NumberSubscriber(Node):
    def __init__(self):
        super().__init__('number_subscriber')
        self.subscription = self.create_subscription(
            Int32, 'numbers', self.callback, 10)

    def callback(self, msg):
        doubled = msg.data * 2
        self.get_logger().info(f'Received: {msg.data} → Doubled: {doubled}')

def main(args=None):
    rclpy.init(args=args)
    node = NumberSubscriber()
    rclpy.spin(node)

if __name__ == '__main__':
    main()