#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class PingNode(Node):
    def __init__(self):
        super().__init__('ping_node')
        
        self.ping_publisher = self.create_publisher(String, '/ping_topic', 10)
        self.pong_subscriber = self.create_subscription(
            String, '/pong_topic', self.pong_callback, 10)
        
        self.timer = self.create_timer(2.0, self.send_ping)  # Every 2 sec
        self.ping_count = 0
        
        self.get_logger().info('Ping node started')

    def send_ping(self):
        self.ping_count += 1
        msg = String()
        msg.data = f"PING #{self.ping_count}"
        self.ping_publisher.publish(msg)
        self.get_logger().info(f'Sent {msg.data}')

    def pong_callback(self, msg):
        expected = f"PING #{self.ping_count}"
        if expected in msg.data:
            self.get_logger().info(f'Received PONG for {expected}')
        else:
            self.get_logger().warn(f'Received unexpected: {msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = PingNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()