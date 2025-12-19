#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from service_practice.srv import TurtlePose

class TurtleStatusServer(Node):
    def __init__(self):
        super().__init__('turtle_status_server')
        self.latest_pose = Pose()
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.srv = self.create_service(TurtlePose, 'get_turtle_pose', self.handle_request)
        self.get_logger().info('Turtle status server ready → /get_turtle_pose')

    def pose_callback(self, msg):
        self.latest_pose = msg

    def handle_request(self, request, response):
        response.x = self.latest_pose.x
        response.y = self.latest_pose.y
        response.theta = self.latest_pose.theta
        response.success = True
        response.message = "Pose retrieved"
        return response

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(TurtleStatusServer())
    rclpy.shutdown()

if __name__ == '__main__':
    main()