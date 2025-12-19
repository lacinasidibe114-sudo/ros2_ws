#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from fleet_interfaces.srv import GetFleetStatus
import time

class FleetDashboard(Node):
    def __init__(self):
        super().__init__('fleet_dashboard')
        self.client = self.create_client(GetFleetStatus, 'get_fleet_status')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting...')

        self.timer = self.create_timer(2.0, self.display_dashboard)  # toutes les 2s

    def display_dashboard(self):
        request = GetFleetStatus.Request()
        request.include_offline_robots = True
        request.robot_type_filter = ''

        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        if future.done():
            resp = future.result()
            if resp is not None:
                self.print_dashboard(resp)
            else:
                self.get_logger().error('Service call failed')

    def print_dashboard(self, status):
        avg = status.average_battery_level
        if avg >= 70:
            battery_color = "\033[92m"  # vert
        elif avg >= 40:
            battery_color = "\033[93m"  # jaune
        else:
            battery_color = "\033[91m"  # rouge

        print("\n" + "═" * 50)
        print("          FLEET HEALTH DASHBOARD          ")
        print("═" * 50)
        print(f" Total Robots        : {status.total_robots:2}")
        print(f" Operational         : {status.operational_robots:2} ✅")
        print(f" On Task             : {status.robots_on_task:2}")
        print(f" Charging            : {status.robots_charging:2}")
        print(f" With Errors         : {status.robots_with_errors:2} {'ALERTE' if status.robots_with_errors > 0 else ''}")
        print(f" Average Battery     : {avg:5.1f}% {battery_color}███\033[0m")
        print("═" * 50 + "\n")

def main(args=None):
    rclpy.init(args=args)
    dashboard = FleetDashboard()
    try:
        rclpy.spin(dashboard)
    except KeyboardInterrupt:
        pass
    finally:
        dashboard.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()