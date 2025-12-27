#!/usr/bin/env python3

import rospy
import time
from std_msgs.msg import Float64, String
from geometry_msgs.msg import Point

class TaskNode:
    def __init__(self):
        rospy.init_node('task_node', anonymous=True)
        
        # Publishers for joints
        self.pub_j1 = rospy.Publisher('/simple_arm/joint1_position_controller/command', Float64, queue_size=10)
        self.pub_j2 = rospy.Publisher('/simple_arm/joint2_position_controller/command', Float64, queue_size=10)
        self.pub_j3 = rospy.Publisher('/simple_arm/joint3_position_controller/command', Float64, queue_size=10)
        self.pub_j4 = rospy.Publisher('/simple_arm/joint4_position_controller/command', Float64, queue_size=10)
        
        # Subscribers
        self.target_sub = rospy.Subscriber("/simple_arm/detected_object", Point, self.obj_callback)
        self.color_sub = rospy.Subscriber("/simple_arm/detected_color", String, self.color_callback)
        
        self.current_target = None
        self.current_color = None
        self.state = "IDLE" # IDLE, MOVING_TO_PICK, PICKING, MOVING_TO_PLACE, PLACING

    def obj_callback(self, msg):
        self.current_target = msg

    def color_callback(self, msg):
        self.current_color = msg.data

    def move_arm(self, j1, j2, j3, j4):
        self.pub_j1.publish(j1)
        self.pub_j2.publish(j2)
        self.pub_j3.publish(j3)
        self.pub_j4.publish(j4)

    def inverse_kinematics_simplified(self, x, y, z):
        # A full IK solver is complex. 
        # For this demo, we use a simple heuristic or look-at logic since it's a "Simple Arm"
        # Base rotation (J1) is just atan2(y, x)
        import math
        theta1 = math.atan2(y, x)
        
        # Extension: simplified "reach" logic for J2, J3
        # For 4DOF RRRP, we tune manually for the demo table spots
        # Hover: J2=-0.5, J3=1.0
        # Pick: J2=0.2, J3=1.5
        
        return theta1, 0.5, 1.0, 0.0 # Placeholder IK

    def run(self):
        rate = rospy.Rate(10)
        while not rospy.is_shutdown():
            if self.state == "IDLE":
                if self.current_target:
                    print(f"Target found at {self.current_target.x}, {self.current_target.y}")
                    self.state = "MOVING_TO_PICK"
            
            elif self.state == "MOVING_TO_PICK":
                # Calculate angles
                import math
                t1 = math.atan2(self.current_target.y, self.current_target.x)
                # Move to hover above object
                self.move_arm(t1, 0.3, 0.5, 0.0) 
                rospy.sleep(2)
                # Dip down
                self.move_arm(t1, 0.6, 0.8, 0.0) 
                rospy.sleep(2)
                self.state = "PICKING"
                
            elif self.state == "PICKING":
                print("Simulating Pick...")
                rospy.sleep(1)
                self.state = "MOVING_TO_PLACE"
                
            elif self.state == "MOVING_TO_PLACE":
                # Sort based on color
                target_y = 0.5 if self.current_color == "red" else -0.5
                target_angle = math.atan2(target_y, 0.0) # approx
                
                self.move_arm(target_angle, 0.3, 0.5, 0.0)
                rospy.sleep(2)
                self.state = "PLACING"
                
            elif self.state == "PLACING":
                print("Placing...")
                self.move_arm(0.0, 0.0, 0.0, 0.0) # Reset
                rospy.sleep(2)
                self.state = "IDLE"
                self.current_target = None # Reset target
            
            rate.sleep()

if __name__ == '__main__':
    try:
        node = TaskNode()
        node.run()
    except rospy.ROSInterruptException:
        pass
