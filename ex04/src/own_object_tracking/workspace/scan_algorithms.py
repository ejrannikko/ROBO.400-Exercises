import cv2
import numpy as np

IMPLEMENTED = True

def make_colored_mask(image_bgr, min_saturation=80, min_value=35):
    """Segment sufficiently vivid pixels from one BGR image.

    Args:
        image_bgr: uint8 NumPy array with shape (H, W, 3), in BGR order.
        min_saturation: Inclusive HSV saturation threshold in [0, 255].
        min_value: Inclusive HSV brightness threshold in [0, 255].
    Returns:
        uint8 binary array with shape (H, W), values 0 or 255.
    """
    # TODO 1 — Expected return: a uint8 HxW binary mask containing only 0 or 255.
    # Hint: cv2.inRange already returns exactly this type of mask.
    # Convert BGR to HSV, then retain every hue whose saturation and value exceed
    # the supplied limits.

    # Get array dimensions
    H, W, channels = image_bgr.shape
    # Initialize new arrays
    image_hsv = np.zeros((H,W,channels), dtype=np.uint8)
    colored_mask = np.zeros((H, W), dtype=np.uint8)
    # Initialize bounds
    lowerb = np.array([0, min_saturation, min_value])
    upperb = np.array([255, 255, 255])
    # Convert bgr to hsv using cvtColor and create mask using inRange
    image_hsv = cv2.cvtColor(src=image_bgr, code=cv2.COLOR_BGR2HSV_FULL)
    colored_mask = cv2.inRange(src=image_hsv, lowerb=lowerb, upperb=upperb)
    return colored_mask

def clean_colored_mask(mask, kernel_size=5):
    """Clean an all-color binary mask with opening followed by closing.

    Args:
        mask: uint8 NumPy array with shape (H, W), values 0 or 255.
        kernel_size: Positive odd integer; ellipse width/height in pixels.
    Returns:
        uint8 array with shape (H, W), containing the cleaned binary mask.
    """
    # TODO 2 — Expected return: a uint8 mask with the same HxW shape as mask.
    # Hint: cv2.morphologyEx already preserves the mask type and shape.
    # Apply OPEN then CLOSE with an elliptical kernel so specks disappear and
    # small holes are filled.
    
    # Create elliptical kernel
    kernel = cv2.getStructuringElement(shape=cv2.MORPH_ELLIPSE, ksize=(kernel_size, kernel_size))
    # Open and then close using defined kernel
    opened = cv2.morphologyEx(src=mask, kernel=kernel, op=cv2.MORPH_OPEN)
    closed = cv2.morphologyEx(src=opened, kernel=kernel, op=cv2.MORPH_CLOSE)
    return closed

def extract_colored_components(mask, min_area=300):
    """Split one binary mask into filtered connected-component masks.

    Args:
        mask: uint8 NumPy array with shape (H, W), values 0 or 255.
        min_area: Minimum component area in pixels; background is excluded.
    Returns:
        List of uint8 (H, W) masks. Sort by increasing centroid u (horizontal
        pixel coordinate); if two u values are equal, sort by increasing v.
    """
    # TODO 3 — Expected return: a list of uint8 HxW masks, one per component.
    # Hint: cv2.connectedComponentsWithStats provides labels, area statistics,
    # and centroids. Ignore background label 0 and areas below min_area. Sort by
    # increasing centroid u (horizontal pixel coordinate). If two components
    # have the same u, place the one with the smaller v coordinate first.
    
    # Get number of labels, labels, stats and centroids from mask using 8-connectivity.
    n_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(image=mask, connectivity=8)
    # Initialize list to store all different labeled masks
    mask_list = []
    # If only background label, return empty list
    if n_labels == 1:
        return mask_list

    # Sort the indeces that are associated with a certain u with respect to increasing u.
    # The associated label with then be label = i + 1 (since we ignored 0 label)
    i_u_sorted = np.argsort(centroids[1:, 0])
    
    # Initalize values used in next loop
    labels_sorted = np.zeros(n_labels-1, dtype=np.uint8)
    u_previous = None
    j = 0
    label_previous = i_u_sorted[j]

    # --- Could have been done simply by using lexsort ---    
    # Sort component labels by increasing u, then increasing v
    # np.lexsort gives the indeces of sorted values in the last key. 
    # If the key holds an two or more equal values, it uses the second to last key.
    #labels_sorted = np.lexsort((centroids[1:, 1], centroids[1:, 0])) + 1
    
    # From the sorted indeces check if cases where two same horizontal positions (u) exist.
    # If they do, sort by growing vertical position (v).
    for i in i_u_sorted:
        # Index 0 is label number 1
        label_current = i + 1
        u_current = centroids[label_current, 0]
        if u_current == u_previous:
            v_current = centroids[label_current, 1]
            v_last = centroids[label_previous, 1]
            # If current vertical position is smaller, use previous label.
            if v_current < v_last:
                labels_sorted[j] = label_previous
                continue
        labels_sorted[j] = label_current
        # Update last used u
        u_previous = centroids[label_current, 0]
        label_previous = i_u_sorted[j]
        j += 1
    
    # Loop through the sorted labels
    for label in labels_sorted:
        # Extract the area of the object for current label
        area = stats[label, cv2.CC_STAT_AREA]
        if area >= min_area:
            # Mark the current labeled object as one and change its value to 255
            label_mask = (labels == label).astype("uint8") * 255
            mask_list.append(label_mask)
    return mask_list

def associate_detections(previous_tracks, current_centers, max_distance=0.10):
    """Associate current world-frame centers with existing tracks.

    Args:
        previous_tracks: Dict[int, ndarray shape (3,)] in metres.
        current_centers: List[ndarray shape (3,)] in metres; it may be empty.
        max_distance: Maximum accepted 3D Euclidean movement in metres.
    Returns:
        List[int | None] with len(current_centers), in detection order.
    """
    # TODO 4 — Expected return: a list containing one integer track ID or None
    # for each current center.
    # Hint: np.linalg.norm computes each Euclidean distance. Build
    # (distance, track_id, detection_index) candidates inside max_distance,
    # process nearest-first, and use each track and detection at most once.

    # Initialize found matching track_IDs to be None. This will be the return value.
    # If no suitable IDs can be found from previous_tracks, then this will be filled with None.
    track_IDs = [None] * len(current_centers)
    # Check if nothing currently tracked
    if len(current_centers)==0:
        return track_IDs

    # Initalize lists:
    nearest_distance_list = []  # List of nearest distances of previous frames with some ID 
    detection_idx_list = []     # List of indeces (relating to current_centers) where the nearest distance of previous frame with some ID was found

    # Loop through all the previous frames and:
    #   - Find the nearest frame from current_centers
    #   - If nearest frame is within max_distance:
    #       - Save the index of the nearest frame from current_centers
    #       - Save the found nearest distance
    for prev_frame in previous_tracks.values():
        k_detections = 0    # Used to track number of times a frame has been found within max distance
        i = 0               # Used to track the index of iterated frames from current_center
        # Create some initial value that is greater than max_distance (needs to pass the below if-statement during first iteration)
        nearest_distance = max_distance + 1
        for current_frame in current_centers:
            current_distance = np.linalg.norm(np.subtract(current_frame, prev_frame))
            if (current_distance <= max_distance) and (current_distance < nearest_distance):
                nearest_distance = current_distance
                detection_idx = i
                k_detections += 1
            i += 1
        # If some frame was found within max distance, save index and distance of frame
        if k_detections != 0:
            nearest_distance_list.append(nearest_distance)
            detection_idx_list.append(detection_idx)

    # If no detections were made, return [None] * len(current_centers)
    if len(detection_idx_list) == 0:
        return track_IDs

    # Sort the indeces of the found nearest distances w.r.t. growing distance
    nearest_i = np.argsort(nearest_distance_list)
    for i in nearest_i:
        # Get the index of the current frames, which was the nearest to previous frame found at index i
        j = detection_idx_list[i]
        # Slot the ID of the previous frame found at index i to the same index where the nearest current frame was found 
        track_IDs[j] = list(previous_tracks.keys())[i]
        


    return track_IDs
