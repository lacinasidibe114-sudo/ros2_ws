#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class SimpleSubscriber(Node):
    def __init__(self):
        super().__init__('simple_subscriber')
        self.subscription = self.create_subscription(
            String, 'my_topic', self.listener_callback, 10)
        
        # Add counter
        self.message_count = 0
        self.get_logger().info('Subscriber started! Waiting for messages...')

    def listener_callback(self, msg):
        self.message_count += 1
        self.get_logger().info(f'I heard: "{msg.data}"')
        # Print total count every time
        self.get_logger().info(f'Total messages received: {self.message_count}')

def main(args=None):
    rclpy.init(args=args)
    node = SimpleSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()