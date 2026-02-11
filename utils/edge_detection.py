"""
Enhanced Edge Detection Module
Advanced flower boundary and shape analysis
"""

import cv2
import numpy as np


def detect_flower_edges(image, method="canny", return_all=True):
    """
    Advanced edge detection with multiple methods
    
    Args:
        image: BGR OpenCV image
        method: "canny", "sobel", or "laplacian"
        return_all: If True, returns all shape metrics
    
    Returns:
        edges, area, perimeter, circularity, contour
    """
    
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection based on method
        if method == "canny":
            edges = cv2.Canny(blurred, 50, 150)
        elif method == "sobel":
            sobelx = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
            edges = np.sqrt(sobelx**2 + sobely**2).astype(np.uint8)
        elif method == "laplacian":
            edges = cv2.Laplacian(blurred, cv2.CV_64F)
            edges = np.uint8(np.absolute(edges))
        else:
            edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, hierarchy = cv2.findContours(
            edges.copy(),
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        if len(contours) == 0:
            # No contours found - return defaults
            return edges, 1000, 100, 0.5, None
        
        # Find the largest contour (main flower)
        main_contour = max(contours, key=cv2.contourArea)
        
        # Calculate shape metrics
        area = cv2.contourArea(main_contour)
        perimeter = cv2.arcLength(main_contour, True)
        
        # Circularity: 4π × area / perimeter²
        # Perfect circle = 1.0, less circular shapes < 1.0
        if perimeter > 0:
            circularity = 4 * np.pi * area / (perimeter ** 2)
            circularity = min(circularity, 1.0)  # Cap at 1.0
        else:
            circularity = 0.0
        
        if return_all:
            return edges, area, perimeter, circularity, main_contour
        else:
            return edges, main_contour
            
    except Exception as e:
        print(f"Edge detection error: {e}")
        # Return safe defaults
        h, w = image.shape[:2]
        default_edges = np.zeros((h, w), dtype=np.uint8)
        return default_edges, 1000, 100, 0.5, None


def get_flower_shape_type(circularity, area):
    """
    Classify flower shape based on circularity and area
    
    Returns:
        Shape type string and suitability score (0-100)
    """
    
    if circularity > 0.85:
        shape_type = "Circular/Round"
        suitability = 95
    elif circularity > 0.70:
        shape_type = "Nearly Circular"
        suitability = 85
    elif circularity > 0.55:
        shape_type = "Oval/Elliptical"
        suitability = 75
    elif circularity > 0.40:
        shape_type = "Irregular/Star-shaped"
        suitability = 60
    else:
        shape_type = "Highly Irregular"
        suitability = 40
    
    # Adjust based on size
    if area < 500:
        suitability -= 10  # Very small
    elif area > 50000:
        suitability -= 5  # Very large
    
    return shape_type, max(0, min(100, suitability))


def detect_flower_symmetry(contour):
    """
    Analyze flower symmetry
    
    Returns:
        Symmetry score (0-100)
    """
    
    if contour is None or len(contour) < 5:
        return 50  # Default
    
    try:
        # Fit an ellipse
        ellipse = cv2.fitEllipse(contour)
        
        # Get major and minor axes
        (center, axes, angle) = ellipse
        major_axis = max(axes)
        minor_axis = min(axes)
        
        # Symmetry score based on axis ratio
        # Perfect circle has ratio = 1
        if major_axis > 0:
            axis_ratio = minor_axis / major_axis
            symmetry_score = axis_ratio * 100
            return min(100, symmetry_score)
        
    except:
        pass
    
    return 50


def get_petal_count_estimate(edges, contour):
    """
    Estimate number of petals from edges
    
    Returns:
        Estimated petal count
    """
    
    if contour is None or len(contour) < 10:
        return 20  # Default estimate
    
    try:
        # Calculate convexity defects (dips between petals)
        hull = cv2.convexHull(contour, returnPoints=False)
        
        if len(hull) > 3 and len(contour) > 3:
            defects = cv2.convexityDefects(contour, hull)
            
            if defects is not None:
                # Count significant defects (gaps between petals)
                significant_defects = 0
                for i in range(defects.shape[0]):
                    s, e, f, d = defects[i, 0]
                    # d is the distance from contour to hull
                    if d > 1000:  # Threshold for significant defect
                        significant_defects += 1
                
                # Estimate petals as number of defects + some base
                petal_estimate = significant_defects + 5
                return min(petal_estimate, 100)
        
    except:
        pass
    
    # Fallback: approximate based on perimeter complexity
    try:
        perimeter = cv2.arcLength(contour, True)
        area = cv2.contourArea(contour)
        
        if area > 0:
            complexity = perimeter / np.sqrt(area)
            petal_estimate = int(complexity * 2)
            return max(5, min(petal_estimate, 100))
    except:
        pass
    
    return 20


def enhance_edges(edges, iterations=1):
    """
    Enhance edge detection results using morphological operations
    """
    
    # Create kernel for morphological operations
    kernel = np.ones((3, 3), np.uint8)
    
    # Dilate to connect nearby edges
    dilated = cv2.dilate(edges, kernel, iterations=iterations)
    
    # Erode to thin the edges
    eroded = cv2.erode(dilated, kernel, iterations=iterations)
    
    return eroded


def get_shape_features(image):
    """
    Comprehensive shape feature extraction
    
    Returns:
        Dictionary with all shape features
    """
    
    edges, area, perimeter, circularity, contour = detect_flower_edges(image)
    
    shape_type, suitability = get_flower_shape_type(circularity, area)
    symmetry = detect_flower_symmetry(contour)
    petal_count = get_petal_count_estimate(edges, contour)
    
    # Calculate compactness
    if perimeter > 0:
        compactness = area / (perimeter ** 2)
    else:
        compactness = 0
    
    # Calculate extent (ratio of contour area to bounding box area)
    extent = 0
    if contour is not None and len(contour) >= 5:
        try:
            x, y, w, h = cv2.boundingRect(contour)
            rect_area = w * h
            if rect_area > 0:
                extent = area / rect_area
        except:
            extent = 0.7
    
    return {
        "edges": edges,
        "area": area,
        "perimeter": perimeter,
        "circularity": circularity,
        "contour": contour,
        "shape_type": shape_type,
        "suitability_score": suitability,
        "symmetry_score": symmetry,
        "estimated_petals": petal_count,
        "compactness": compactness,
        "extent": extent
    }


def visualize_shape_analysis(image, features):
    """
    Create a visual representation of shape analysis
    
    Returns:
        Annotated image
    """
    
    result = image.copy()
    contour = features.get("contour")
    
    if contour is not None:
        # Draw contour
        cv2.drawContours(result, [contour], -1, (0, 255, 0), 2)
        
        # Draw bounding box
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(result, (x, y), (x+w, y+h), (255, 0, 0), 2)
        
        # Draw centroid
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
            cv2.circle(result, (cx, cy), 5, (0, 0, 255), -1)
        
        # Try to draw fitted ellipse
        if len(contour) >= 5:
            try:
                ellipse = cv2.fitEllipse(contour)
                cv2.ellipse(result, ellipse, (255, 255, 0), 2)
            except:
                pass
    
    return result