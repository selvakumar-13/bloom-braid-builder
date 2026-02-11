"""
Enhanced Color Feature Extraction
Advanced color analysis for flower images
"""

import cv2
import numpy as np

# Make sklearn optional - use fallback if not available
try:
    from sklearn.cluster import KMeans
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("sklearn not available - using fallback for color clustering")


def rgb_to_hex(rgb):
    """Convert RGB tuple to hex color code"""
    return "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2])


def rgb_to_hsv(rgb):
    """Convert RGB to HSV color space"""
    rgb_normalized = np.uint8([[rgb]])
    hsv = cv2.cvtColor(rgb_normalized, cv2.COLOR_RGB2HSV)
    return tuple(hsv[0][0])


def get_color_name_advanced(rgb):
    """
    Advanced color naming with more categories
    """
    r, g, b = rgb
    
    # Calculate relative intensities
    total = r + g + b
    if total == 0:
        return "Black"
    
    # Normalize
    r_norm = r / total
    g_norm = g / total
    b_norm = b / total
    
    # Calculate brightness
    brightness = (r + g + b) / 3
    
    # Calculate saturation
    max_rgb = max(r, g, b)
    min_rgb = min(r, g, b)
    saturation = (max_rgb - min_rgb) / max_rgb if max_rgb > 0 else 0
    
    # White and light colors
    if brightness > 200 and saturation < 0.2:
        return "White"
    
    if brightness > 220:
        if r > 230 and g > 220 and b > 180:
            return "Cream"
        elif r > g and r > b:
            return "Light Pink"
        elif g > r and g > b:
            return "Light Green"
        return "Light"
    
    # Dark colors
    if brightness < 50:
        return "Dark"
    
    # Gray
    if saturation < 0.15:
        return "Gray"
    
    # Hue-based classification for saturated colors
    hsv = rgb_to_hsv(rgb)
    hue = hsv[0]
    
    # Red/Pink spectrum (0-20, 340-360 in standard, but OpenCV uses 0-180)
    if (hue < 10 or hue > 160):
        if saturation < 0.3:
            return "Pink"
        elif brightness > 150:
            return "Light Red"
        else:
            return "Red"
    
    # Orange (20-40 in standard, 10-25 in OpenCV)
    elif hue < 15:
        if r > 200 and g > 100 and g < 180:
            return "Orange"
        return "Orange-Red"
    
    # Yellow (40-70 in standard, 25-35 in OpenCV)
    elif hue < 35:
        if g > r * 0.8:
            return "Yellow"
        return "Golden"
    
    # Yellow-Green (70-85)
    elif hue < 45:
        return "Yellow-Green"
    
    # Green (85-160)
    elif hue < 80:
        if saturation > 0.4:
            return "Green"
        return "Light Green"
    
    # Cyan (160-200)
    elif hue < 100:
        return "Cyan"
    
    # Blue (200-260)
    elif hue < 130:
        if brightness < 100:
            return "Dark Blue"
        elif saturation > 0.5:
            return "Blue"
        return "Sky Blue"
    
    # Purple/Violet (260-300)
    elif hue < 150:
        if r > b:
            return "Magenta"
        return "Purple"
    
    # Magenta (300-340)
    else:
        return "Magenta"


def extract_dominant_colors(image, n_colors=3):
    """
    Extract top N dominant colors using K-means clustering
    Falls back to simple histogram method if sklearn not available
    
    Returns:
        List of (rgb, percentage) tuples
    """
    
    # Resize for faster processing
    img = cv2.resize(image, (150, 150))
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Reshape to 2D array of pixels
    pixels = img_rgb.reshape(-1, 3)
    
    # Remove very dark/background pixels (optional)
    mask = pixels.sum(axis=1) > 30
    pixels = pixels[mask]
    
    if len(pixels) == 0:
        return [((128, 128, 128), 100)]
    
    if SKLEARN_AVAILABLE:
        # Use K-means clustering
        try:
            kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
            kmeans.fit(pixels)
            
            # Get colors and their frequencies
            colors = kmeans.cluster_centers_.astype(int)
            labels = kmeans.labels_
            
            # Count occurrences
            counts = np.bincount(labels)
            percentages = (counts / len(labels)) * 100
            
            # Sort by percentage
            sorted_indices = np.argsort(percentages)[::-1]
            
            results = []
            for idx in sorted_indices:
                color_rgb = tuple(colors[idx])
                percentage = percentages[idx]
                results.append((color_rgb, round(percentage, 1)))
            
            return results
            
        except Exception as e:
            print(f"K-means error: {e}")
            # Fall through to fallback method
    
    # Fallback method using histogram binning
    try:
        # Quantize colors to reduce to n_colors
        # Divide each channel into bins
        bins_per_channel = int(np.ceil(n_colors ** (1/3)))
        
        quantized = (pixels // (256 // bins_per_channel)) * (256 // bins_per_channel)
        
        # Count unique colors
        unique_colors, counts = np.unique(quantized.reshape(-1, 3), axis=0, return_counts=True)
        
        # Get top n_colors
        top_indices = np.argsort(counts)[::-1][:n_colors]
        
        total_pixels = len(pixels)
        results = []
        for idx in top_indices:
            color_rgb = tuple(unique_colors[idx])
            percentage = (counts[idx] / total_pixels) * 100
            results.append((color_rgb, round(percentage, 1)))
        
        return results
        
    except Exception as e:
        print(f"Histogram fallback error: {e}")
        # Last resort: return average color
        avg_color = pixels.mean(axis=0).astype(int)
        return [(tuple(avg_color), 100.0)]


def extract_color_features(image, detailed=False):
    """
    Enhanced color feature extraction
    
    Args:
        image: BGR OpenCV image
        detailed: If True, returns multiple dominant colors
    
    Returns:
        Dictionary with color features
    """
    
    try:
        # Resize for consistency
        img = cv2.resize(image, (200, 200))
        
        # Convert to RGB
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Method 1: Simple average color
        avg_color = np.mean(rgb.reshape(-1, 3), axis=0).astype(int)
        r, g, b = avg_color
        
        # Method 2: Median color (more robust to outliers)
        median_color = np.median(rgb.reshape(-1, 3), axis=0).astype(int)
        
        # Get color name
        color_name = get_color_name_advanced(tuple(avg_color))
        
        # Convert to other color spaces
        hsv = rgb_to_hsv(tuple(avg_color))
        hex_code = rgb_to_hex(tuple(avg_color))
        
        # Calculate color statistics
        color_std = np.std(rgb.reshape(-1, 3), axis=0)
        color_variety = color_std.mean()  # Measure of color variation
        
        features = {
            "color_name": color_name,
            "rgb": tuple(avg_color),
            "hex": hex_code,
            "hsv": hsv,
            "median_rgb": tuple(median_color),
            "color_variety": round(float(color_variety), 2)
        }
        
        # Add detailed analysis if requested
        if detailed:
            dominant_colors = extract_dominant_colors(img, n_colors=3)
            features["dominant_colors"] = dominant_colors
            
            # Color harmony suggestions
            features["complementary_color"] = calculate_complementary(tuple(avg_color))
            features["analogous_colors"] = calculate_analogous(tuple(avg_color))
        
        return features
        
    except Exception as e:
        print(f"Color extraction error: {e}")
        # Return safe defaults
        return {
            "color_name": "Unknown",
            "rgb": (128, 128, 128),
            "hex": "#808080",
            "hsv": (0, 0, 128),
            "median_rgb": (128, 128, 128),
            "color_variety": 0.0
        }


def calculate_complementary(rgb):
    """
    Calculate complementary color (opposite on color wheel)
    """
    r, g, b = rgb
    
    # Simple complement: invert each channel
    comp_r = 255 - r
    comp_g = 255 - g
    comp_b = 255 - b
    
    return (comp_r, comp_g, comp_b)


def calculate_analogous(rgb):
    """
    Calculate analogous colors (adjacent on color wheel)
    """
    # Convert to HSV
    hsv = rgb_to_hsv(rgb)
    h, s, v = hsv
    
    # Shift hue by ±30 degrees (±17 in OpenCV scale)
    h1 = (h + 17) % 180
    h2 = (h - 17) % 180
    
    # Convert back to RGB
    hsv1 = np.uint8([[[h1, s, v]]])
    rgb1 = cv2.cvtColor(hsv1, cv2.COLOR_HSV2RGB)[0][0]
    
    hsv2 = np.uint8([[[h2, s, v]]])
    rgb2 = cv2.cvtColor(hsv2, cv2.COLOR_HSV2RGB)[0][0]
    
    return [tuple(rgb1), tuple(rgb2)]


def get_color_temperature(rgb):
    """
    Classify color as warm or cool
    
    Returns:
        "Warm", "Cool", or "Neutral"
    """
    r, g, b = rgb
    
    # Calculate color temperature index
    # Warm colors have more red/yellow, cool have more blue
    warmth = (r + g/2) - b
    
    if warmth > 50:
        return "Warm"
    elif warmth < -50:
        return "Cool"
    else:
        return "Neutral"


def analyze_color_distribution(image):
    """
    Analyze how colors are distributed in the image
    
    Returns:
        Dictionary with distribution metrics
    """
    
    img = cv2.resize(image, (200, 200))
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Calculate histogram for each channel
    hist_r = cv2.calcHist([rgb], [0], None, [256], [0, 256])
    hist_g = cv2.calcHist([rgb], [1], None, [256], [0, 256])
    hist_b = cv2.calcHist([rgb], [2], None, [256], [0, 256])
    
    # Find peaks (dominant intensities)
    peak_r = np.argmax(hist_r)
    peak_g = np.argmax(hist_g)
    peak_b = np.argmax(hist_b)
    
    # Calculate uniformity (how concentrated the distribution is)
    uniformity_r = np.max(hist_r) / np.sum(hist_r)
    uniformity_g = np.max(hist_g) / np.sum(hist_g)
    uniformity_b = np.max(hist_b) / np.sum(hist_b)
    
    avg_uniformity = (uniformity_r + uniformity_g + uniformity_b) / 3
    
    return {
        "peak_intensities": (int(peak_r), int(peak_g), int(peak_b)),
        "uniformity": round(float(avg_uniformity), 3),
        "is_uniform": avg_uniformity > 0.05
    }


def get_color_palette_suggestion(primary_color):
    """
    Suggest a color palette for garland design
    
    Returns:
        List of RGB colors that work well together
    """
    
    # Get complementary and analogous colors
    complementary = calculate_complementary(primary_color)
    analogous = calculate_analogous(primary_color)
    
    # Create a harmonious palette
    palette = [
        primary_color,
        analogous[0],
        complementary,
        (255, 255, 255),  # White accent
    ]
    
    return palette


def visualize_color_palette(colors, width=100, height=100):
    """
    Create a visual representation of color palette
    
    Returns:
        NumPy array (image) showing the colors
    """
    
    n_colors = len(colors)
    palette_img = np.zeros((height, width * n_colors, 3), dtype=np.uint8)
    
    for i, color in enumerate(colors):
        palette_img[:, i*width:(i+1)*width] = color[::-1]  # BGR format
    
    return palette_img