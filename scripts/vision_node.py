#!/usr/bin/env python3

import rospy
import cv2
import numpy as np
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from geometry_msgs.msg import Point
from std_msgs.msg import String

class VisionNode:
    def __init__(self):
        rospy.init_node('vision_node', anonymous=True)
        self.bridge = CvBridge()
        self.image_sub = rospy.Subscriber("/simple_arm/camera1/image_raw", Image, self.callback)
        self.object_pub = rospy.Publisher("/simple_arm/detected_object", Point, queue_size=10)
        self.color_pub = rospy.Publisher("/simple_arm/detected_color", String, queue_size=10)

    def callback(self, data):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        except CvBridgeError as e:
            print(e)
            return

        # HSV Conversion
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        # Define colors (H values: Red ~0/180, Blue ~120)
        # Red wraparound
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        lower_blue = np.array([110, 100, 100])
        upper_blue = np.array([130, 255, 255])

        mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask_red = mask_red1 + mask_red2
        
        mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)

        # Find Centroids
        self.process_mask(mask_red, "red", cv_image)
        self.process_mask(mask_blue, "blue", cv_image)

        # Optional: Show Image (Note: OpenCV GUI often fails in headless simulation, good for local)
        # cv2.imshow("Camera View", cv_image)
        # cv2.waitKey(1)

    def process_mask(self, mask, color_name, cv_image):
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > 100:  # Filter noise
                M = cv2.moments(cnt)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Coordinate Transform (Pixel -> 3D)
                    # Simple assumption: Camera is at (0.5, 0, 1.5) looking down
                    # Image center (400, 400) corresponds to (0.5, 0)
                    # FOV calc or simple linear mapping for flat table
                    
                    # Basic mapping for 800x800 image, 1.5m height, fov 1.39 (~80 deg)
                    # This needs calibration in real life. Here is a simplified scalar.
                    # x_world = camera_x + (v - height/2) * scale
                    # y_world = camera_y - (u - width/2) * scale  (camera frame rotation)
                    
                    scale = 0.0035 # approximate for 1.5m height
                    
                    # Image coords: u (cx), v (cy)
                    # Camera frame: x=right, y=down, z=forward
                    # World frame: x=forward, y=left, z=up (standard ROS)
                    
                    # Pixel offset from center
                    u_offset = cx - 400
                    v_offset = cy - 400
                    
                    # Convert to world (based on fixed camera setup in URDF)
                    # Camera is at x=0.5, y=0. Looking DOWN.
                    # Image Right (u+) -> Camera Right -> World -Y
                    # Image Down (v+) -> Camera Down -> World -X
                    
                    world_x = 0.5 - (v_offset * scale)
                    world_y = 0.0 - (u_offset * scale)
                    
                    # Publish
                    p = Point()
                    p.x = world_x
                    p.y = world_y
                    p.z = 0.05 # object height
                    self.object_pub.publish(p)
                    self.color_pub.publish(color_name)
                    
                    # Draw
                    cv2.circle(cv_image, (cx, cy), 5, (0, 255, 0), -1)

if __name__ == '__main__':
    try:
        VisionNode()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
