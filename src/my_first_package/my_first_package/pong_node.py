#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class PongNode(Node):
    def __init__(self):
        super().__init__('pong_node')
        
        self.ping_sub = self.create_subscription(
            String, '/ping_topic', self.ping_callback, 10)
        self.pong_pub = self.create_publisher(String, '/pong_topic', 10)
        
        self.get_logger().info('Pong node started - waiting for PING')

    def ping_callback(self, msg):
        self.get_logger().info(f'Received {msg.data}, sending PONG')
        response = String()
        response.data = f"PONG for {msg.data}"
        self.pong_pub.publish(response)

def main(args=None):
    rclpy.init(args=args)
    node = PongNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()