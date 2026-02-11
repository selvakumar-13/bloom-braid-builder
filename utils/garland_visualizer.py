"""
Fixed Garland Visualizer - Properly handles transparency
"""

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
import random
import numpy as np


def generate_curve(shape, W, H, points=220):
    """Generate curve points for different garland shapes"""
    
    curve = []
    
    if shape == "U_SHAPE":
        for t in range(points):
            x = int(80 + t * (W - 160) / points)
            y = int(120 + 180 * ((t - points/2) / (points/2))**2)
            curve.append((x, y))
    
    elif shape == "DEEP_U":
        for t in range(points):
            x = int(80 + t * (W - 160) / points)
            y = int(120 + 280 * ((t - points/2) / (points/2))**2)
            curve.append((x, y))
    
    elif shape == "STRAIGHT":
        for t in range(points):
            x = int(80 + t * (W - 160) / points)
            y = H // 2
            curve.append((x, y))
    
    elif shape == "OVAL":
        for t in range(points):
            angle = 2 * math.pi * t / points
            x = int(W/2 + 320 * math.cos(angle))
            y = int(H/2 + 160 * math.sin(angle))
            curve.append((x, y))
    
    elif shape == "VERTICAL":
        for t in range(points):
            x = W // 2 + int(20 * math.sin(t * 0.1))
            y = int(60 + t * (H - 120) / points)
            curve.append((x, y))
    
    elif shape == "HEART":
        for t in range(points):
            angle = 2 * math.pi * t / points
            x = int(W/2 + 160 * (16 * math.sin(angle)**3))
            y = int(H/2 - 160 * (13 * math.cos(angle) - 5 * math.cos(2*angle) 
                                  - 2 * math.cos(3*angle) - math.cos(4*angle)) / 13)
            curve.append((x, y))
    
    else:
        return generate_curve("U_SHAPE", W, H, points)
    
    return curve


def draw_garland(
    pattern,
    flower_image,
    shape="U_SHAPE",
    width_type="Single Strand",
    **kwargs  # Accept but ignore extra args for compatibility
):
    """
    Create realistic garland visualization with proper transparency
    """
    
    # Canvas setup
    W, H = 900, 520
    
    # Start with light gray background (RGB mode)
    canvas = Image.new("RGB", (W, H), (245, 245, 245))
    
    # Ensure flower has transparency
    flower_base = flower_image.convert("RGBA")
    
    # Generate curve path
    curve = generate_curve(shape, W, H)
    
    flower_index = 0
    
    # Draw flowers along curve
    for i in range(0, len(curve), 5):
        if flower_index >= len(pattern):
            break
        
        cx, cy = curve[i]
        
        # Create cluster of flowers for fullness
        cluster_size = random.randint(4, 6)
        
        for layer in range(cluster_size):
            # Vary size slightly
            size = random.randint(38, 52)
            flower = flower_base.resize((size, size), Image.LANCZOS)
            
            # Rotate for natural look
            rotation = random.randint(-25, 25)
            flower = flower.rotate(rotation, resample=Image.BICUBIC, expand=True)
            
            # Calculate position with randomness
            ox = random.randint(-18, 18)
            oy = random.randint(-18, 18) + layer * 2
            
            paste_x = int(cx + ox - flower.width // 2)
            paste_y = int(cy + oy - flower.height // 2)
            
            # Paste flower with alpha channel for transparency
            try:
                canvas.paste(flower, (paste_x, paste_y), mask=flower)
            except Exception as e:
                # Fallback without mask if there's an issue
                try:
                    # Convert flower to RGB and paste
                    flower_rgb = Image.new('RGB', flower.size, (245, 245, 245))
                    flower_rgb.paste(flower, (0, 0), flower)
                    canvas.paste(flower_rgb, (paste_x, paste_y))
                except:
                    pass  # Skip this flower if all fails
        
        flower_index += 1
    
    return canvas