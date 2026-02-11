"""
Enhanced Pattern Generator
Creates various garland patterns with multiple flower types
"""

from PIL import Image, ImageEnhance
import random
import numpy as np


def adjust_flower_color(flower_image, hue_shift=0, saturation=1.0, brightness=1.0):
    """
    Adjust flower color for pattern variations
    
    Args:
        flower_image: PIL Image (RGBA)
        hue_shift: Hue shift amount (-180 to 180)
        saturation: Saturation multiplier (0.0 to 2.0)
        brightness: Brightness multiplier (0.0 to 2.0)
    
    Returns:
        Adjusted flower image
    """
    
    try:
        import cv2
        
        # Convert to numpy array
        img_array = np.array(flower_image)
        
        # Separate alpha channel if exists
        if img_array.shape[2] == 4:
            rgb = img_array[:, :, :3]
            alpha = img_array[:, :, 3]
        else:
            rgb = img_array
            alpha = None
        
        # Convert to HSV
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(float)
        
        # Adjust hue
        hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180
        
        # Adjust saturation
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * saturation, 0, 255)
        
        # Adjust brightness
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * brightness, 0, 255)
        
        # Convert back to RGB
        rgb_adjusted = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        
        # Recombine with alpha if it existed
        if alpha is not None:
            result = np.dstack([rgb_adjusted, alpha])
            return Image.fromarray(result, 'RGBA')
        else:
            return Image.fromarray(rgb_adjusted, 'RGB')
            
    except Exception as e:
        print(f"Color adjustment error: {e}")
        return flower_image


def create_color_variant(flower_image, variant_type="pink"):
    """
    Create predefined color variants
    """
    
    variants = {
        "pink": (10, 1.2, 1.0),
        "yellow": (30, 1.0, 1.1),
        "orange": (20, 1.3, 1.0),
        "white": (0, 0.3, 1.3),
        "red": (0, 1.5, 0.9),
        "purple": (-30, 1.2, 0.9),
        "blue": (-60, 1.0, 1.0),
    }
    
    if variant_type in variants:
        hue, sat, bright = variants[variant_type]
        return adjust_flower_color(flower_image, hue, sat, bright)
    else:
        return flower_image


def generate_pattern(count, flower_image_rgba, pattern_type, secondary_color=None):
    """
    Enhanced pattern generation with multiple pattern types
    
    Args:
        count: Number of flowers
        flower_image_rgba: Base flower image (RGBA)
        pattern_type: Pattern style
        secondary_color: Optional secondary color variant
    
    Returns:
        List of (flower_image, label) tuples
    """
    
    pattern = []
    
    # Ensure RGBA
    base_flower = flower_image_rgba.convert("RGBA")
    
    # Create color variants
    variants = {
        "primary": base_flower,
        "pink": create_color_variant(base_flower, "pink"),
        "yellow": create_color_variant(base_flower, "yellow"),
        "orange": create_color_variant(base_flower, "orange"),
        "white": create_color_variant(base_flower, "white"),
        "red": create_color_variant(base_flower, "red"),
    }
    
    if pattern_type == "Single Color":
        # All flowers same color
        for i in range(count):
            pattern.append((base_flower, "single"))
    
    elif pattern_type == "Alternating Colors":
        # Alternate between primary and secondary
        secondary = variants.get("pink", base_flower)
        
        for i in range(count):
            if i % 2 == 0:
                pattern.append((base_flower, "primary"))
            else:
                pattern.append((secondary, "secondary"))
    
    elif pattern_type == "Gradient":
        # Gradually shift from one color to another
        for i in range(count):
            progress = i / max(count - 1, 1)
            
            # Interpolate between colors
            hue_shift = int(progress * 60)  # 0 to 60 degrees
            brightness = 1.0 + progress * 0.2  # Slightly brighter
            
            flower = adjust_flower_color(base_flower, hue_shift, 1.0, brightness)
            pattern.append((flower, f"gradient_{i}"))
    
    elif pattern_type == "Random":
        # Random color selection
        color_names = ["primary", "pink", "yellow", "orange", "white"]
        
        for i in range(count):
            color = random.choice(color_names)
            flower = variants.get(color, base_flower)
            pattern.append((flower, color))
    
    elif pattern_type == "Tricolor":
        # Three colors in sequence
        colors = ["primary", "pink", "yellow"]
        
        for i in range(count):
            color = colors[i % 3]
            flower = variants.get(color, base_flower)
            pattern.append((flower, color))
    
    elif pattern_type == "Clustered":
        # Groups of same color
        cluster_size = 3
        colors = ["primary", "pink", "yellow", "white"]
        
        for i in range(count):
            color_idx = (i // cluster_size) % len(colors)
            color = colors[color_idx]
            flower = variants.get(color, base_flower)
            pattern.append((flower, color))
    
    elif pattern_type == "Symmetrical":
        # Mirror pattern from center
        half = count // 2
        colors = ["primary", "pink", "yellow"]
        
        for i in range(count):
            # Distance from center
            dist_from_center = abs(i - half)
            color_idx = dist_from_center % len(colors)
            color = colors[color_idx]
            flower = variants.get(color, base_flower)
            pattern.append((flower, color))
    
    elif pattern_type == "Ombre":
        # Gradual fade from vibrant to pale
        for i in range(count):
            progress = i / max(count - 1, 1)
            
            # Reduce saturation and increase brightness
            saturation = 1.0 - progress * 0.5
            brightness = 1.0 + progress * 0.3
            
            flower = adjust_flower_color(base_flower, 0, saturation, brightness)
            pattern.append((flower, f"ombre_{i}"))
    
    else:
        # Default: single color
        for i in range(count):
            pattern.append((base_flower, "single"))
    
    return pattern


def generate_multiflower_pattern(flower_types, counts, pattern_type="alternating"):
    """
    Generate pattern with multiple flower types
    
    Args:
        flower_types: List of (flower_image, name) tuples
        counts: List of counts for each flower type
        pattern_type: How to arrange multiple types
    
    Returns:
        List of (flower_image, label) tuples
    """
    
    pattern = []
    
    if pattern_type == "alternating":
        # Cycle through flower types
        total_count = sum(counts)
        type_idx = 0
        type_count = 0
        
        for i in range(total_count):
            flower_img, flower_name = flower_types[type_idx]
            pattern.append((flower_img, flower_name))
            
            type_count += 1
            if type_count >= counts[type_idx]:
                type_idx = (type_idx + 1) % len(flower_types)
                type_count = 0
    
    elif pattern_type == "sequential":
        # All of one type, then all of next
        for (flower_img, flower_name), count in zip(flower_types, counts):
            for _ in range(count):
                pattern.append((flower_img, flower_name))
    
    elif pattern_type == "random":
        # Random distribution
        # Create weighted list
        weighted_types = []
        for (flower_img, flower_name), count in zip(flower_types, counts):
            weighted_types.extend([(flower_img, flower_name)] * count)
        
        random.shuffle(weighted_types)
        pattern = weighted_types
    
    return pattern


def create_pattern_preview(pattern, width=800, height=100):
    """
    Create a visual preview of the pattern
    
    Returns:
        PIL Image showing the pattern sequence
    """
    
    if not pattern:
        return Image.new('RGB', (width, height), (255, 255, 255))
    
    # Create canvas
    preview = Image.new('RGBA', (width, height), (255, 255, 255, 255))
    
    # Calculate flower size and spacing
    flower_count = min(len(pattern), 20)  # Show max 20 flowers
    flower_width = width // flower_count
    flower_size = min(flower_width - 10, height - 10)
    
    # Place flowers
    for i in range(flower_count):
        if i >= len(pattern):
            break
        
        flower_img, _ = pattern[i]
        
        # Resize flower
        flower_resized = flower_img.resize((flower_size, flower_size), Image.LANCZOS)
        
        # Position
        x = i * flower_width + (flower_width - flower_size) // 2
        y = (height - flower_size) // 2
        
        # Paste
        preview.paste(flower_resized, (x, y), flower_resized)
    
    return preview.convert('RGB')


def get_pattern_description(pattern_type):
    """
    Get description of what each pattern type does
    """
    
    descriptions = {
        "Single Color": "All flowers in the same color - classic and elegant",
        "Alternating Colors": "Alternates between two colors - creates visual rhythm",
        "Gradient": "Smooth color transition - modern and sophisticated",
        "Random": "Random color selection - playful and dynamic",
        "Tricolor": "Three colors in sequence - traditional and festive",
        "Clustered": "Groups of same color - bold visual impact",
        "Symmetrical": "Mirror pattern from center - balanced and harmonious",
        "Ombre": "Gradual fade effect - trendy and eye-catching"
    }
    
    return descriptions.get(pattern_type, "Custom pattern")


def analyze_pattern_complexity(pattern):
    """
    Analyze the complexity of a pattern
    
    Returns:
        Dictionary with pattern statistics
    """
    
    if not pattern:
        return {
            "total_flowers": 0,
            "unique_types": 0,
            "complexity": "None"
        }
    
    # Count unique flower types
    labels = [label for _, label in pattern]
    unique_labels = set(labels)
    
    # Calculate complexity
    if len(unique_labels) == 1:
        complexity = "Simple"
    elif len(unique_labels) <= 3:
        complexity = "Moderate"
    else:
        complexity = "Complex"
    
    return {
        "total_flowers": len(pattern),
        "unique_types": len(unique_labels),
        "complexity": complexity,
        "label_distribution": {label: labels.count(label) for label in unique_labels}
    }


def export_pattern_json(pattern):
    """
    Export pattern as JSON data for storage/reconstruction
    
    Returns:
        Dictionary representation of pattern
    """
    
    return {
        "total_count": len(pattern),
        "sequence": [{"index": i, "type": label} for i, (_, label) in enumerate(pattern)]
    }