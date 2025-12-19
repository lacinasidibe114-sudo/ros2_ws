#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from example_interfaces.srv import Trigger

class EmergencyStop(Node):
    def __init__(self):
        super().__init__('emergency_stop')
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.emergency = False

        self.stop_srv = self.create_service(Trigger, 'emergency_stop', self.stop_callback)
        self.reset_srv = self.create_service(Trigger, 'reset_movement', self.reset_callback)

        self.get_logger().info('Emergency Stop System Active')

    def stop_callback(self, request, response):
        if self.emergency:
            response.success = False
            response.message = "Already stopped"
        else:
            self.emergency = True
            self.publish_zero()
            response.success = True
            response.message = "EMERGENCY STOP ENGAGED"
            self.get_logger().warn(response.message)
        return response

    def reset_callback(self, request, response):
        if not self.emergency:
            response.success = False
            response.message = "Not in emergency state"
        else:
            self.emergency = False
            response.success = True
            response.message = "Movement reset - safe to move"
            self.get_logger().info(response.message)
        return response

    def publish_zero(self):
        msg = Twist()
        msg.linear.x = 0.0
        msg.angular.z = 0.0
        self.pub.publish(msg)

    def spin(self):
        while rclpy.ok():
            if self.emergency:
                self.publish_zero()
            rclpy.spin_once(self, timeout_sec=0.1)

def main(args=None):
    rclpy.init(args=args)
    node = EmergencyStop()
    node.get_logger().info("Emergency system ready. Use teleop normally.")
    node.spin()
    rclpy.shutdown()

if __name__ == '__main__':
    main()