#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn, Kill
from example_interfaces.srv import Trigger

class MultiTurtleManager(Node):
    def __init__(self):
        super().__init__('multi_turtle_manager')
        self.turtles = set()

        self.spawn_srv = self.create_service(
            Spawn, 'spawn_turtle', self.spawn_callback)
        self.kill_srv = self.create_service(
            Kill, 'kill_turtle', self.kill_callback)
        self.list_srv = self.create_service(
            Trigger, 'list_turtles', self.list_callback)

        self.spawn_client = self.create_client(Spawn, '/spawn')
        self.kill_client = self.create_client(Kill, '/kill')

        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /spawn service...')

    def spawn_callback(self, request, response):
        name = request.name if request.name != "" else f"turtle_{len(self.turtles)+1}"
        if name in self.turtles:
            response.success = False
            response.message = f"Turtle {name} already exists!"
            return response

        future = self.spawn_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        if future.result() is not None:
            self.turtles.add(name)
            self.get_logger().info(f'Spawned turtle: {name}')
            response.success = True
            response.message = f"Spawned {name}"
        else:
            response.success = False
            response.message = "Failed to spawn"

        return response

    def kill_callback(self, request, response):
        name = request.name
        if name not in self.turtles:
            response.success = False
            response.message = f"Turtle {name} not found"
            return response

        kill_req = Kill.Request()
        kill_req.name = name
        future = self.kill_client.call_async(kill_req)
        rclpy.spin_until_future_complete(self, future)

        if future.result() is not None:
            self.turtles.remove(name)
            response.success = True
            response.message = f"Killed {name}"
        else:
            response.success = False
            response.message = "Failed to kill"

        return response

    def list_callback(self, request, response):
        names = ", ".join(sorted(self.turtles)) if self.turtles else "none"
        response.success = True
        response.message = f"Active turtles: {names}"
        return response

def main(args=None):
    rclpy.init(args=args)
    node = MultiTurtleManager()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()