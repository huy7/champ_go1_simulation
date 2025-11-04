#!/usr/bin/env python3

import rospy
from gazebo_msgs.srv import GetModelState
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Pose, Twist
import time

def get_robot_position():
    # Initialize ROS node
    rospy.init_node('robot_control_node')
    
    # Get robot name from parameter server
    robot_name = rospy.get_param('robot_name', 'go1_1')
    rospy.loginfo(f"Robot name: {robot_name}")
    
    # Create service client for Gazebo get_model_state
    service_name = '/gazebo/get_model_state'
    rospy.wait_for_service(service_name)
    get_model_state = rospy.ServiceProxy(service_name, GetModelState)
    
    # Create publisher for odometry
    odom_pub = rospy.Publisher('odom', Odometry, queue_size=10)
    
    # Loop to continuously get and print position
    rate = rospy.Rate(1)  # 1 Hz
    
    while not rospy.is_shutdown():
        try:
            # Call the service to get model state
            response = get_model_state(robot_name, 'world')
            
            # Get current time
            current_time = rospy.get_time()
            
            # Extract position and orientation
            pos = response.pose.position
            ori = response.pose.orientation
            lin_vel = response.twist.linear
            ang_vel = response.twist.angular
            
            # # Log position and time
            # rospy.loginfo(f"[{current_time}] Position - X: {pos.x:.4f}, Y: {pos.y:.4f}, Z: {pos.z:.4f}")
            # # Log orientation
            # rospy.loginfo(f"[{current_time}] Orientation - X: {ori.x:.4f}, Y: {ori.y:.4f}, Z: {ori.z:.4f}, W: {ori.w:.4f}")


            # Create and publish odometry message
            odom_msg = Odometry()
            odom_msg.header.stamp = rospy.Time.now()
            odom_msg.header.frame_id = 'odom'
            odom_msg.child_frame_id = robot_name
            odom_msg.pose.pose.position = pos
            odom_msg.pose.pose.orientation = ori
            odom_msg.twist.twist.linear = lin_vel
            odom_msg.twist.twist.angular = ang_vel
            
            odom_pub.publish(odom_msg)
            
        except rospy.ServiceException as e:
            rospy.logerr(f"Service call failed: {e}")
        
        rate.sleep()

if __name__ == '__main__':
    try:
        get_robot_position()
    except rospy.ROSInterruptException:
        pass
