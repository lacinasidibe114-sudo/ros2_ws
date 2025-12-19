#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from fleet_interfaces.msg import FleetCommand

class EmergencyStop(Node):
    def __init__(self):
        super().__init__('emergency_stop')
        pub = self.create_publisher(FleetCommand, 'fleet_command', 10)
        
        cmd = FleetCommand()
        cmd.command_id = 'EMERGENCY_STOP'
        cmd.command_type = 'stop'
        cmd.priority = 10
        
        pub.publish(cmd)
        self.get_logger().info('🚨 EMERGENCY STOP SENT TO ALL ROBOTS')
        
        # Exit after publishing
        rclpy.shutdown()

def main():
    rclpy.init()
    EmergencyStop()

if __name__ == '__main__':
    main()