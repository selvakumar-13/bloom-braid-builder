"""
Background Removal Module
Removes background from flower images for clean garland design
"""

import numpy as np
from PIL import Image
import cv2


def remove_background(image, method="grabcut", threshold=240):
    """
    Remove background from flower image
    
    Args:
        image: PIL Image (RGBA or RGB)
        method: "grabcut", "threshold", or "contour"
        threshold: Brightness threshold for background (0-255)
    
    Returns:
        PIL Image with transparent background
    """
    
    try:
        # Convert to numpy array
        img_array = np.array(image.convert('RGB'))
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        if method == "grabcut":
            return remove_background_grabcut(img_bgr)
        elif method == "threshold":
            return remove_background_threshold(img_bgr, threshold)
        elif method == "contour":
            return remove_background_contour(img_bgr)
        else:
            return remove_background_grabcut(img_bgr)
            
    except Exception as e:
        print(f"Background removal error: {e}")
        # Return original image with white background removed
        return simple_background_removal(image)


def remove_background_grabcut(img_bgr):
    """
    Use GrabCut algorithm for accurate background removal
    """
    
    try:
        # Create mask
        mask = np.zeros(img_bgr.shape[:2], np.uint8)
        
        # Create background and foreground models
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        
        # Define ROI (assume flower is in center)
        height, width = img_bgr.shape[:2]
        margin = 20
        rect = (margin, margin, width - 2*margin, height - 2*margin)
        
        # Apply GrabCut
        cv2.grabCut(img_bgr, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        
        # Create binary mask
        mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
        
        # Apply mask
        result = img_bgr * mask2[:, :, np.newaxis]
        
        # Convert back to PIL with alpha channel
        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        result_rgba = np.dstack([result_rgb, mask2 * 255])
        
        return Image.fromarray(result_rgba, 'RGBA')
        
    except Exception as e:
        print(f"GrabCut error: {e}")
        return simple_background_removal(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)))


def remove_background_threshold(img_bgr, threshold=240):
    """
    Simple threshold-based background removal (good for white backgrounds)
    """
    
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        # Create binary mask (bright pixels = background)
        _, mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
        
        # Morphological operations to clean up mask
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Convert to 0-1 range
        mask_normalized = mask.astype(float) / 255.0
        
        # Apply mask to each channel
        result = img_bgr.copy()
        for i in range(3):
            result[:, :, i] = result[:, :, i] * mask_normalized
        
        # Convert to RGBA
        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        result_rgba = np.dstack([result_rgb, mask])
        
        return Image.fromarray(result_rgba, 'RGBA')
        
    except Exception as e:
        print(f"Threshold error: {e}")
        return simple_background_removal(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)))


def remove_background_contour(img_bgr):
    """
    Contour-based background removal
    """
    
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Create mask
        mask = np.zeros(img_bgr.shape[:2], dtype=np.uint8)
        
        if contours:
            # Find largest contour (main flower)
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Fill the contour
            cv2.drawContours(mask, [largest_contour], -1, 255, -1)
            
            # Smooth the edges
            mask = cv2.GaussianBlur(mask, (5, 5), 0)
        
        # Apply mask
        result_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        result_rgba = np.dstack([result_rgb, mask])
        
        return Image.fromarray(result_rgba, 'RGBA')
        
    except Exception as e:
        print(f"Contour error: {e}")
        return simple_background_removal(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)))


def simple_background_removal(image):
    """
    Fallback simple background removal for white/light backgrounds
    """
    
    try:
        # Convert to RGBA if not already
        img_rgba = image.convert('RGBA')
        data = np.array(img_rgba)
        
        # Get RGB channels
        r, g, b, a = data[:, :, 0], data[:, :, 1], data[:, :, 2], data[:, :, 3]
        
        # Define background as bright pixels (close to white)
        # Pixels with R, G, B all > 240 are considered background
        mask = (r > 240) & (g > 240) & (b > 240)
        
        # Set alpha channel to 0 for background pixels
        data[mask, 3] = 0
        
        return Image.fromarray(data, 'RGBA')
        
    except Exception as e:
        print(f"Simple removal error: {e}")
        # Return original image
        return image.convert('RGBA')


def refine_edges(image, iterations=2):
    """
    Refine edges of the cutout flower
    """
    
    try:
        data = np.array(image)
        
        if data.shape[2] != 4:
            return image
        
        alpha = data[:, :, 3]
        
        # Morphological operations to smooth edges
        kernel = np.ones((3, 3), np.uint8)
        
        # Dilate then erode to close small holes
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_CLOSE, kernel, iterations=iterations)
        
        # Slight Gaussian blur for smoother edges
        alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
        
        # Update alpha channel
        data[:, :, 3] = alpha
        
        return Image.fromarray(data, 'RGBA')
        
    except Exception as e:
        print(f"Edge refinement error: {e}")
        return image


def add_shadow_to_cutout(image, offset=(5, 5), blur_radius=10, opacity=0.5):
    """
    Add a subtle shadow to the cutout flower
    """
    
    try:
        # Create shadow layer
        shadow = Image.new('RGBA', image.size, (0, 0, 0, 0))
        
        # Get alpha channel as shadow shape
        data = np.array(image)
        alpha = data[:, :, 3]
        
        # Create shadow from alpha
        shadow_data = np.zeros_like(data)
        shadow_data[:, :, 3] = (alpha * opacity).astype(np.uint8)
        
        shadow_img = Image.fromarray(shadow_data, 'RGBA')
        
        # Blur shadow
        from PIL import ImageFilter
        shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(blur_radius))
        
        # Composite shadow and image
        result = Image.new('RGBA', image.size, (0, 0, 0, 0))
        result.paste(shadow_img, offset)
        result.paste(image, (0, 0), image)
        
        return result
        
    except Exception as e:
        print(f"Shadow addition error: {e}")
        return image


def auto_crop(image, padding=10):
    """
    Automatically crop to flower bounds with padding
    """
    
    try:
        # Get bounding box of non-transparent pixels
        data = np.array(image)
        
        if data.shape[2] != 4:
            return image
        
        alpha = data[:, :, 3]
        
        # Find non-zero alpha pixels
        rows = np.any(alpha > 0, axis=1)
        cols = np.any(alpha > 0, axis=0)
        
        if not np.any(rows) or not np.any(cols):
            return image
        
        y_min, y_max = np.where(rows)[0][[0, -1]]
        x_min, x_max = np.where(cols)[0][[0, -1]]
        
        # Add padding
        y_min = max(0, y_min - padding)
        y_max = min(image.height, y_max + padding)
        x_min = max(0, x_min - padding)
        x_max = min(image.width, x_max + padding)
        
        # Crop
        cropped = image.crop((x_min, y_min, x_max, y_max))
        
        return cropped
        
    except Exception as e:
        print(f"Auto-crop error: {e}")
        return image


def process_flower_image(image, remove_bg=True, refine=True, crop=True):
    """
    Complete flower image processing pipeline
    
    Args:
        image: Input PIL Image
        remove_bg: Whether to remove background
        refine: Whether to refine edges
        crop: Whether to auto-crop
    
    Returns:
        Processed PIL Image (RGBA)
    """
    
    result = image.convert('RGBA')
    
    if remove_bg:
        result = remove_background(result, method="grabcut")
    
    if refine:
        result = refine_edges(result, iterations=2)
    
    if crop:
        result = auto_crop(result, padding=15)
    
    return result