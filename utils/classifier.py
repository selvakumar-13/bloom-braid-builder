"""
Enhanced Flower Classifier
Supports multiple flower types with confidence scoring
"""

import numpy as np
from PIL import Image
import cv2


# Flower database with characteristics
FLOWER_DATABASE = {
    "Rose": {
        "petal_count_range": (20, 50),
        "color_preference": ["red", "pink", "white", "yellow"],
        "circularity_range": (0.6, 0.9)
    },
    "Jasmine": {
        "petal_count_range": (5, 8),
        "color_preference": ["white", "cream"],
        "circularity_range": (0.7, 1.0)
    },
    "Marigold": {
        "petal_count_range": (30, 100),
        "color_preference": ["orange", "yellow"],
        "circularity_range": (0.8, 1.0)
    },
    "Lotus": {
        "petal_count_range": (15, 25),
        "color_preference": ["pink", "white"],
        "circularity_range": (0.7, 0.95)
    },
    "Hibiscus": {
        "petal_count_range": (5, 5),
        "color_preference": ["red", "pink", "orange"],
        "circularity_range": (0.6, 0.85)
    },
    "Chrysanthemum": {
        "petal_count_range": (20, 100),
        "color_preference": ["white", "yellow", "pink"],
        "circularity_range": (0.75, 1.0)
    },
    "Daisy": {
        "petal_count_range": (12, 25),
        "color_preference": ["white", "yellow"],
        "circularity_range": (0.8, 0.95)
    }
}


def get_dominant_color_name(rgb):
    """
    Enhanced color classification
    """
    r, g, b = rgb
    
    # Normalize
    total = r + g + b
    if total == 0:
        return "black"
    
    r_norm, g_norm, b_norm = r/total, g/total, b/total
    
    # White/Light colors
    if r > 200 and g > 200 and b > 200:
        return "white"
    
    # Cream
    if r > 230 and g > 220 and b > 180:
        return "cream"
    
    # Yellow/Orange spectrum
    if r > 200 and g > 150:
        if r > g * 1.2:
            return "orange"
        return "yellow"
    
    # Red/Pink spectrum
    if r > max(g, b) * 1.3:
        if r > 200 and g > 100:
            return "pink"
        return "red"
    
    # Purple
    if r > 100 and b > 100 and r > g and b > g:
        return "purple"
    
    # Blue
    if b > max(r, g):
        return "blue"
    
    # Green
    if g > max(r, b):
        return "green"
    
    return "mixed"


def estimate_petal_count(image):
    """
    Estimate number of petals using contour analysis
    """
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
        
        # Apply threshold
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) > 0:
            # Find the largest contour (main flower)
            main_contour = max(contours, key=cv2.contourArea)
            
            # Approximate the contour
            epsilon = 0.02 * cv2.arcLength(main_contour, True)
            approx = cv2.approxPolyDP(main_contour, epsilon, True)
            
            # Rough petal count estimation
            petal_estimate = len(approx)
            
            return max(5, min(petal_estimate, 100))
    except:
        return 20  # Default estimate


def calculate_circularity(image):
    """
    Calculate circularity of the flower
    """
    try:
        gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) > 0:
            contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            
            if perimeter > 0:
                circularity = 4 * np.pi * area / (perimeter ** 2)
                return min(circularity, 1.0)
    except:
        pass
    
    return 0.7  # Default


def classify_flower(image, return_details=False):
    """
    Enhanced flower classification with confidence scoring
    
    Args:
        image: PIL Image object
        return_details: If True, returns detailed classification info
    
    Returns:
        flower_name (str), confidence (float), [details (dict) if return_details=True]
    """
    
    try:
        # Resize for consistent analysis
        img_resized = image.resize((300, 300))
        img_array = np.array(img_resized)
        
        # Extract features
        # 1. Color analysis
        avg_color = img_array.reshape(-1, 3).mean(axis=0).astype(int)
        color_name = get_dominant_color_name(avg_color)
        
        # 2. Petal count estimation
        petal_count = estimate_petal_count(img_resized)
        
        # 3. Circularity
        circularity = calculate_circularity(img_resized)
        
        # Score each flower type
        scores = {}
        
        for flower_name, characteristics in FLOWER_DATABASE.items():
            score = 0.0
            
            # Color matching (40% weight)
            if color_name.lower() in [c.lower() for c in characteristics["color_preference"]]:
                score += 40
            else:
                # Partial credit for similar colors
                score += 10
            
            # Petal count matching (30% weight)
            min_petals, max_petals = characteristics["petal_count_range"]
            if min_petals <= petal_count <= max_petals:
                score += 30
            else:
                # Partial credit based on distance
                distance = min(abs(petal_count - min_petals), abs(petal_count - max_petals))
                score += max(0, 30 - distance)
            
            # Circularity matching (30% weight)
            min_circ, max_circ = characteristics["circularity_range"]
            if min_circ <= circularity <= max_circ:
                score += 30
            else:
                # Partial credit
                distance = min(abs(circularity - min_circ), abs(circularity - max_circ))
                score += max(0, 30 - distance * 50)
            
            scores[flower_name] = score
        
        # Find best match
        best_flower = max(scores, key=scores.get)
        confidence = scores[best_flower]
        
        # Ensure confidence is reasonable
        confidence = min(confidence, 100.0)
        confidence = max(confidence, 50.0)  # Minimum 50% confidence
        
        if return_details:
            details = {
                "color": color_name,
                "estimated_petals": petal_count,
                "circularity": round(circularity, 3),
                "all_scores": scores
            }
            return best_flower, confidence, details
        
        return best_flower, confidence
        
    except Exception as e:
        print(f"Classification error: {e}")
        return "Unknown Flower", 75.0


def classify_flower_batch(images):
    """
    Classify multiple flowers at once
    
    Args:
        images: List of PIL Image objects
    
    Returns:
        List of (flower_name, confidence) tuples
    """
    results = []
    for img in images:
        flower, conf = classify_flower(img)
        results.append((flower, conf))
    return results


def get_flower_recommendations(flower_name):
    """
    Get complementary flowers for garland design
    """
    complementary = {
        "Rose": ["Jasmine", "Baby's Breath"],
        "Jasmine": ["Rose", "Marigold"],
        "Marigold": ["Jasmine", "Chrysanthemum"],
        "Lotus": ["Jasmine", "Rose"],
        "Hibiscus": ["Jasmine", "Marigold"],
        "Chrysanthemum": ["Rose", "Daisy"],
        "Daisy": ["Chrysanthemum", "Baby's Breath"]
    }
    
    return complementary.get(flower_name, ["Jasmine", "Rose"])


# For backward compatibility
def simple_classify(image):
    """Simple classification returning just name and confidence"""
    return classify_flower(image, return_details=False)