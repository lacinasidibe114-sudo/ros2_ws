#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from fleet_interfaces.msg import RobotStatus, FleetCommand
from fleet_interfaces.srv import GetFleetStatus, AssignTask
from rcl_interfaces.msg import ParameterDescriptor


class FleetMonitor(Node):
    """
    Monitors all robots in the fleet and provides status aggregation.
    """
    
    def __init__(self):
        super().__init__('fleet_monitor')
        
        # ============================================
        # PARAMETERS
        # ============================================
        self.declare_parameter('monitor_rate', 2.0,
            ParameterDescriptor(description='How often to log fleet summary (Hz)'))
        self.declare_parameter('alert_on_low_battery', True,
            ParameterDescriptor(description='Log warnings for low battery'))
        self.declare_parameter('alert_on_errors', True,
            ParameterDescriptor(description='Log errors from robots'))
        self.declare_parameter('low_battery_fleet_threshold', 30.0,
            ParameterDescriptor(description='Battery % that triggers warning'))
        self.declare_parameter('robot_namespaces', ['robot_alpha', 'robot_beta', 'robot_gamma'],
            ParameterDescriptor(description='List of robot namespaces to monitor'))

        # Get parameter values
        self.monitor_rate = self.get_parameter('monitor_rate').value
        self.alert_battery = self.get_parameter('alert_on_low_battery').value
        self.alert_errors = self.get_parameter('alert_on_errors').value
        self.battery_threshold = self.get_parameter('low_battery_fleet_threshold').value
        self.robot_namespaces = self.get_parameter('robot_namespaces').value

        # ============================================
        # SUBSCRIBERS
        # ============================================
        self.status_subscribers = []
        for namespace in self.robot_namespaces:
            topic_name = f'/{namespace}/robot_status'
            sub = self.create_subscription(
                RobotStatus, topic_name, self.status_callback, 10)
            self.status_subscribers.append(sub)
            self.get_logger().info(f'Subscribed to {topic_name}')

        # ============================================
        # PUBLISHER
        # ============================================
        self.command_pub = self.create_publisher(FleetCommand, '/fleet_command', 10)

        # ============================================
        # SERVICES
        # ============================================
        self.status_srv = self.create_service(
            GetFleetStatus, 'get_fleet_status', self.get_fleet_status_callback)

        # EXERCICE 5 : Service AssignTask ajouté ici
        self.assign_task_srv = self.create_service(
            AssignTask, '/assign_task', self.assign_task_callback)

        # ============================================
        # TIMER
        # ============================================
        self.timer = self.create_timer(1.0 / self.monitor_rate, self.monitor_callback)

        # ============================================
        # STATE
        # ============================================
        self.robots = {}  # robot_id → latest RobotStatus

        self.get_logger().info('Fleet Monitor started!')
        self.get_logger().info(f'Monitoring {len(self.robot_namespaces)} robot namespaces')

    # ------------------------------------------------------------------
    def status_callback(self, msg):
        self.robots[msg.robot_id] = msg

        if self.alert_battery and msg.battery_percentage < self.battery_threshold:
            self.get_logger().warn(f'{msg.robot_id}: Low battery ({msg.battery_percentage}%)')

        if self.alert_errors and msg.active_errors:
            self.get_logger().error(f'{msg.robot_id}: Errors: {", ".join(msg.active_errors)}')

    # ------------------------------------------------------------------
    def monitor_callback(self):
        if not self.robots:
            self.get_logger().info('Waiting for robots to report...')
            return

        total = len(self.robots)
        operational = sum(1 for r in self.robots.values() if r.is_operational)
        on_task = sum(1 for r in self.robots.values() if r.task_status not in ['idle', 'charging'])
        charging = sum(1 for r in self.robots.values() if r.is_charging)
        with_errors = sum(1 for r in self.robots.values() if r.active_errors)
        avg_battery = sum(r.battery_percentage for r in self.robots.values()) / total

        self.get_logger().info(
            f'Fleet: {total} robots | '
            f'{operational} operational | '
            f'{on_task} on task | '
            f'{charging} charging | '
            f'{avg_battery:.1f}% avg battery'
        )
        if with_errors > 0:
            self.get_logger().warn(f'{with_errors} robots have errors!')

    # ------------------------------------------------------------------
    def get_fleet_status_callback(self, request, response):
        robots = list(self.robots.values())

        if request.robot_type_filter:
            robots = [r for r in robots if r.robot_type == request.robot_type_filter]
        if not request.include_offline_robots:
            robots = [r for r in robots if r.is_operational]

        response.total_robots = len(robots)
        response.operational_robots = sum(1 for r in robots if r.is_operational)
        response.robots_on_task = sum(1 for r in robots if r.task_status not in ['idle', 'charging'])
        response.robots_charging = sum(1 for r in robots if r.is_charging)
        response.robots_with_errors = sum(1 for r in robots if r.active_errors)
        response.robot_ids = [r.robot_id for r in robots]
        response.average_battery_level = sum(r.battery_percentage for r in robots)/len(robots) if robots else 0.0

        return response

    # ------------------------------------------------------------------
    # EXERCICE 5 : Service AssignTask – pleinement fonctionnel
    # ------------------------------------------------------------------
    def assign_task_callback(self, request, response):
        robot_id = request.robot_id

        # 1. Le robot est-il connu ?
        if robot_id not in self.robots:
            response.success = False
            response.message = f"Robot {robot_id} unknown or offline"
            return response

        latest_status = self.robots[robot_id]

        # 2. Le robot est-il disponible ?
        if latest_status.task_status not in ['idle', 'charging']:
            response.success = False
            response.message = f"Robot {robot_id} is busy ({latest_status.task_status})"
            return response

        # 3. Batterie suffisante ?
        if latest_status.battery_percentage < 30:
            response.success = False
            response.message = f"Robot {robot_id} battery too low ({latest_status.battery_percentage}%)"
            return response

        # 4. Tout est OK → on envoie la commande
        cmd = FleetCommand()
        cmd.command_id = request.task_id
        cmd.timestamp = self.get_clock().now().to_msg()
        cmd.command_type = "task"
        cmd.task_description = request.task_type
        cmd.target_robot_ids = [robot_id]
        cmd.priority = 8
        cmd.max_velocity = request.max_velocity
        cmd.timeout = request.estimated_duration

        self.command_pub.publish(cmd)

        # Réponse positive
        response.success = True
        response.message = f"Task {request.task_id} assigned to {robot_id}"
        response.assigned_robot_id = robot_id
        response.estimated_completion_time = request.estimated_duration

        self.get_logger().info(f'Task {request.task_id} assigned to {robot_id} ({request.task_type})')

        return response


# ----------------------------------------------------------------------
def main(args=None):
    rclpy.init(args=args)
    node = FleetMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()