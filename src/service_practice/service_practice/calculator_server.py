#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts
from std_msgs.msg import String

class CalculatorServer(Node):
    def __init__(self):
        super().__init__('calculator_server')
        self.srv = self.create_service(AddTwoInts, 'calculate', self.handle_calculation)
        self.get_logger().info('Calculator Service Ready (add, subtract, multiply, divide)')

    def handle_calculation(self, request, response):
        a = request.a
        b = request.b

        # Use the unused fields or interpret via logging if needed
        # Here we just use a and b, but we'll interpret operation via a simple rule or extend later
        # For simplicity: we'll use the sum field trick: positive = add, negative b = subtract, etc.
        # Better: create custom service later, but for now extend AddTwoInts creatively

        # Let's interpret:
        # a > 0, b > 0 -> add
        # b < 0 -> subtract a - |b|
        # a < 0 -> multiply |a| * b
        # both negative -> divide |a|/|b|
        if a >= 0 and b >= 0:
            response.sum = a + b
            op = "add"
        elif b < 0:
            result = a + b  # b is negative → subtract
            response.sum = result
            op = "subtract"
        elif a < 0 and b > 0:
            result = abs(a) * b
            response.sum = result
            op = "multiply"
        elif a < 0 and b < 0:
            if b == 0:
                self.get_logger().error("Division by zero attempted!")
                return None  # Don't respond, or we can use custom srv later
            result = abs(a) // abs(b)  # integer division
            response.sum = result
            op = "divide"
        else:
            response.sum = 0
            op = "unknown"

        if b < 0 and a < 0:
            if b == 0:
                self.get_logger().warn("Division by zero blocked!")
                response.sum = 0
        else:
            self.get_logger().info(f'{op}: {a} and {b} = {response.sum}')

        return response

def main(args=None):
    rclpy.init(args=args)
    node = CalculatorServer()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()