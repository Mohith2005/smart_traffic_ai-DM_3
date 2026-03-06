def assign_lane(x_center, y_center, frame_width, frame_height):
    """
    Assigns a lane (1, 2, 3, or 4) based on the (x, y) coordinates of a bounding box center.
    The frame is divided into four equal quadrants.
    
    Lane 1: Top-Left
    Lane 2: Top-Right
    Lane 3: Bottom-Left
    Lane 4: Bottom-Right
    """
    if x_center < frame_width / 2:
        if y_center < frame_height / 2:
            return 1  # Top-Left
        else:
            return 3  # Bottom-Left
    else:
        if y_center < frame_height / 2:
            return 2  # Top-Right
        else:
            return 4  # Bottom-Right

def draw_lane_lines(frame):
    """
    Draws crossing lines to visually divide the frame into 4 quadrants.
    """
    import cv2
    height, width = frame.shape[:2]
    # Draw horizontal line
    cv2.line(frame, (0, int(height/2)), (width, int(height/2)), (0, 255, 255), 2)
    # Draw vertical line
    cv2.line(frame, (int(width/2), 0), (int(width/2), height), (0, 255, 255), 2)
    
    # Label the lanes
    cv2.putText(frame, "Lane 1", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, "Lane 2", (int(width/2) + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, "Lane 3", (10, int(height/2) + 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, "Lane 4", (int(width/2) + 10, int(height/2) + 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return frame
