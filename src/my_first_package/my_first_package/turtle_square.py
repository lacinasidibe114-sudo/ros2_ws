#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time
import sys

class TurtleSquare(Node):
    def __init__(self):
        super().__init__('turtle_square')
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # Run once
        self.draw_square()

    def move_forward(self, duration=2.0, speed=2.0):
        twist = Twist()
        twist.linear.x = speed
        twist.angular.z = 0.0
        self.publisher_.publish(twist)
        time.sleep(duration)
        self.stop()

    def turn_left(self, duration=1.0, angular_speed=1.57):  # ~90 degrees
        twist = Twist()
        twist.linear.x = 0.0
        twist.angular.z = angular_speed
        self.publisher_.publish(twist)
        time.sleep(duration)
        self.stop()

    def stop(self):
        twist = Twist()
        self.publisher_.publish(twist)

    def draw_square(self):
        self.get_logger().info('Drawing a square...')
        for _ in range(4):
            self.move_forward(2.0, 2.0)   # 2 seconds forward
            self.turn_left(1.1, 1.6)      # ~90° turn
        self.get_logger().info('Square complete!')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = TurtleSquare()
    # Node shuts down after drawing

if __name__ == '__main__':
    main()