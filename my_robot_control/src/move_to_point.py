#!/usr/bin/env python3

import rospy
import math
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from tf.transformations import euler_from_quaternion

class MoveToPoint:
    def __init__(self, target_x, target_y):
        rospy.init_node('move_to_point_node')
        
        # Target position
        self.target_x = target_x
        self.target_y = target_y
        
        # Current position and orientation
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_theta = 0.0
        
        # Control parameters
        self.distance_threshold = 0.1  # meters
        self.angle_threshold = 0.2    # radians (increased from 0.05)
        self.linear_speed = 0.5        # m/s
        self.angular_speed = 0.5       # rad/s (reduced from 1.0)
        
        # Subscribe to odometry
        rospy.Subscriber('odom', Odometry, self.odom_callback)
        
        # Publisher for velocity commands
        self.cmd_vel_pub = rospy.Publisher('cmd_vel', Twist, queue_size=10)
        
        rospy.loginfo(f"Moving to target: ({self.target_x}, {self.target_y})")
    
    def odom_callback(self, msg):
        """Update current position and orientation from odometry"""
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        # Extract yaw from quaternion
        quat = msg.pose.pose.orientation
        _, _, self.current_theta = euler_from_quaternion(
            [quat.x, quat.y, quat.z, quat.w]
        )
        # Log current position and orientation
        rospy.loginfo(f"Current position: ({self.current_x:.2f}, {self.current_y:.2f}), Theta: {self.current_theta:.2f} rad")

    
    def calculate_distance(self):
        """Calculate distance to target"""
        dx = self.target_x - self.current_x
        dy = self.target_y - self.current_y
        return math.sqrt(dx**2 + dy**2)
    
    def calculate_angle_error(self):
        """Calculate angle error to target"""
        dx = self.target_x - self.current_x
        dy = self.target_y - self.current_y
        target_angle = math.atan2(dy, dx)
        
        # Calculate angle difference
        angle_error = target_angle - self.current_theta
        
        # Normalize angle to [-pi, pi]
        while angle_error > math.pi:
            angle_error -= 2 * math.pi
        while angle_error < -math.pi:
            angle_error += 2 * math.pi
        
        return angle_error, target_angle
    
    def move_to_target(self):
        """Main control loop"""
        rate = rospy.Rate(10)  # 10 Hz
        
        while not rospy.is_shutdown():
            distance = self.calculate_distance()
            angle_error, target_angle = self.calculate_angle_error()
            
            # rospy.loginfo(f"Distance: {distance:.3f}m, Angle error: {angle_error:.3f}rad")
            
            # Check if reached target
            if distance < self.distance_threshold:
                rospy.loginfo("Target reached!")
                cmd = Twist()
                self.cmd_vel_pub.publish(cmd)
                break
            
            # First align to target direction
            if abs(angle_error) > self.angle_threshold:
                cmd = Twist()
                cmd.angular.z = self.angular_speed if angle_error > 0 else -self.angular_speed
                self.cmd_vel_pub.publish(cmd)
            else:
                # Move forward to target
                cmd = Twist()
                cmd.linear.x = self.linear_speed
                cmd.angular.z = angle_error * 0.5  # Proportional steering
                self.cmd_vel_pub.publish(cmd)
            
            rate.sleep()

if __name__ == '__main__':
    try:
        # Target point: (8, 10)
        mover = MoveToPoint(target_x=8.0, target_y=10.0)
        mover.move_to_target()
    except rospy.ROSInterruptException:
        pass
