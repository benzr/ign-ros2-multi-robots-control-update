import rclpy
from rclpy.node import Node
from control_msgs.msg import JointTrajectoryControllerState
from std_msgs.msg import Float64

class MyNode(Node):
    def __init__(self):
        super().__init__("simple_test")


        # Declare parameters
        self.declare_parameter('print_values', 'yes')
        self.print_values = True

        # Retrieve parameter values from command line
        print_values_str = self.get_parameter('print_values').get_parameter_value().string_value.lower()
        if print_values_str == "no" or print_values_str == "n":
            self.print_values = False

        # Use the parameter values
        self.get_logger().info(f'print_values: {self.print_values}')

        self.cnt1 = 0
        self.cnt2 = 0
        self.subscription = self.create_subscription(
            JointTrajectoryControllerState,
            "/robot1/joint_trajectory_controller/state",
            self.callback1,
            10
        )
        self.subscription = self.create_subscription(
            JointTrajectoryControllerState,
            "/robot2/joint_trajectory_controller/state",
            self.callback2,
            10
        )
        self.publisher1a = self.create_publisher(Float64, "/robot1/turret_actual_position", 10)
        self.publisher2a = self.create_publisher(Float64, "/robot2/turret_actual_position", 10)
        self.publisher1d = self.create_publisher(Float64, "/robot1/turret_desired_position", 10)
        self.publisher2d = self.create_publisher(Float64, "/robot2/turret_desired_position", 10)

    def callback1(self, msg):
        # Process the received message
        # Access specific fields as needed
        # self.get_logger().info("Received message:")
        # self.get_logger().info(f"Joint names: {msg.joint_names}")
        if self.print_values:
            self.cnt1 += 1
            if self.cnt1 == 20:
                self.get_logger().info(f"Actual positions [1]: {msg.actual.positions}")
                self.cnt1 = 0
        # ... process other fields as needed
        # Publish the actual position to the output topic
        actual_position = Float64()
        actual_position.data = msg.actual.positions[0]  # Publish the first joint's actual position
        self.publisher1a.publish(actual_position)
        desired_position = Float64()
        desired_position.data = msg.desired.positions[0]  # Publish the first joint's desired position
        self.publisher1d.publish(desired_position)


    def callback2(self, msg):
        if self.print_values:
            self.cnt2 += 1
            if self.cnt2 == 20:
                self.get_logger().info(f"Actual positions [2]: {msg.actual.positions}")
                self.cnt2 = 0
        actual_position = Float64()
        actual_position.data = msg.actual.positions[0]  # Publish the first joint's actual position
        self.publisher2a.publish(actual_position)
        desired_position = Float64()
        desired_position.data = msg.desired.positions[0]  # Publish the first joint's desired position
        self.publisher2d.publish(desired_position)

def main(args=None):
    rclpy.init(args=args)
    node = MyNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()
