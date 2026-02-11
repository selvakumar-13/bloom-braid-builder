"""
Enhanced Garland Mathematics
Accurate calculations for flower count, spacing, and materials
"""

import math
import numpy as np


def estimate_flower_count(area, circularity, garland_length_cm, spacing_mm, 
                          width_type="Single Strand", shape="U_SHAPE"):
    """
    Enhanced flower count estimation with multiple factors
    
    Args:
        area: Flower area in pixels
        circularity: Shape circularity (0-1)
        garland_length_cm: Total garland length
        spacing_mm: Spacing between flowers
        width_type: "Single Strand", "Double Strand", or "Triple Strand"
        shape: Garland shape type
    
    Returns:
        Estimated flower count (int)
    """
    
    # Estimate flower diameter from area
    radius = math.sqrt(area / math.pi)
    diameter_px = radius * 2
    
    # Convert to approximate cm (tuned scaling factor)
    # This assumes typical phone camera resolution
    diameter_cm = diameter_px * 0.06  # Empirically tuned
    
    # Adjust for circularity (irregular flowers need more space)
    if circularity < 0.5:
        diameter_cm *= 1.3  # 30% more space for irregular
    elif circularity < 0.7:
        diameter_cm *= 1.15  # 15% more space
    
    # Convert spacing to cm
    spacing_cm = spacing_mm / 10.0
    
    # Effective space per flower
    effective_space = diameter_cm + spacing_cm
    
    # Adjust for garland shape
    shape_multipliers = {
        "U_SHAPE": 1.0,
        "DEEP_U": 1.15,      # Deeper curve needs more flowers
        "STRAIGHT": 0.95,    # Straight is most efficient
        "OVAL": 1.1,         # Full circle needs more
        "VERTICAL": 1.0,
        "HEART": 1.2,        # Complex shape
        "WAVE": 1.05,
        "SPIRAL": 1.3,       # Spiral uses most flowers
    }
    
    shape_mult = shape_multipliers.get(shape, 1.0)
    adjusted_length = garland_length_cm * shape_mult
    
    # Calculate base count
    base_count = adjusted_length / effective_space
    
    # Adjust for strand width
    strand_multipliers = {
        "Single Strand": 1.0,
        "Double Strand": 2.2,   # Not exactly 2x due to overlap
        "Triple Strand": 3.5,   # More overlap in triple
    }
    
    strand_mult = strand_multipliers.get(width_type, 1.0)
    total_count = base_count * strand_mult
    
    # Round and ensure minimum
    count = int(round(total_count))
    count = max(count, 10)  # Minimum 10 flowers
    
    return count


def calculate_actual_length(flower_count, flower_diameter_cm, spacing_mm, shape="U_SHAPE"):
    """
    Calculate actual garland length from flower count
    
    Returns:
        Actual length in cm
    """
    
    spacing_cm = spacing_mm / 10.0
    effective_space = flower_diameter_cm + spacing_cm
    
    # Base length
    base_length = flower_count * effective_space
    
    # Adjust for shape compression/extension
    shape_factors = {
        "U_SHAPE": 0.95,      # Curves compress slightly
        "DEEP_U": 0.90,       # More compression
        "STRAIGHT": 1.0,      # No change
        "OVAL": 0.92,         # Circle compression
        "VERTICAL": 1.0,
        "HEART": 0.88,
        "WAVE": 0.98,
        "SPIRAL": 0.85,
    }
    
    factor = shape_factors.get(shape, 1.0)
    actual_length = base_length * factor
    
    return actual_length


def estimate_materials(flower_count, garland_length_cm, width_type="Single Strand"):
    """
    Estimate additional materials needed
    
    Returns:
        Dictionary with material quantities
    """
    
    materials = {
        "thread_meters": 0,
        "needle_count": 1,
        "pins_count": 0,
        "wire_meters": 0,
    }
    
    # Thread calculation
    # Need roughly 1.5x the garland length for threading
    base_thread = garland_length_cm * 1.5 / 100  # Convert to meters
    
    if width_type == "Double Strand":
        materials["thread_meters"] = base_thread * 2
        materials["pins_count"] = int(flower_count * 0.5)  # Pin strands together
    elif width_type == "Triple Strand":
        materials["thread_meters"] = base_thread * 3
        materials["pins_count"] = int(flower_count * 0.7)
    else:
        materials["thread_meters"] = base_thread
        materials["pins_count"] = int(flower_count * 0.2)  # Occasional pins
    
    # Wire for structure (optional)
    if garland_length_cm > 200:  # For long garlands
        materials["wire_meters"] = garland_length_cm / 100
    
    # Round thread to practical amounts
    materials["thread_meters"] = math.ceil(materials["thread_meters"])
    
    return materials


def estimate_cost(flower_count, materials, cost_per_flower=5, thread_cost_per_meter=10):
    """
    Estimate total cost
    
    Returns:
        Dictionary with cost breakdown
    """
    
    costs = {
        "flowers": flower_count * cost_per_flower,
        "thread": materials["thread_meters"] * thread_cost_per_meter,
        "pins": materials["pins_count"] * 1,  # ₹1 per pin
        "wire": materials.get("wire_meters", 0) * 15,  # ₹15 per meter
        "miscellaneous": 50,  # Base cost for tools, etc.
    }
    
    costs["total"] = sum(costs.values())
    
    return costs


def estimate_time(flower_count, width_type="Single Strand", complexity="medium"):
    """
    Estimate assembly time
    
    Returns:
        Dictionary with time breakdown (in minutes)
    """
    
    # Base time per flower
    base_time_per_flower = {
        "simple": 0.3,    # 18 seconds per flower
        "medium": 0.5,    # 30 seconds per flower
        "complex": 0.8,   # 48 seconds per flower
    }
    
    time_per = base_time_per_flower.get(complexity, 0.5)
    
    # Threading time
    threading_time = flower_count * time_per
    
    # Adjustment time
    strand_multipliers = {
        "Single Strand": 1.0,
        "Double Strand": 1.3,  # Extra time to align
        "Triple Strand": 1.5,
    }
    
    mult = strand_multipliers.get(width_type, 1.0)
    threading_time *= mult
    
    times = {
        "preparation": 15,           # Preparing flowers and materials
        "threading": threading_time,
        "adjustment": 10,            # Final adjustments
        "total": 15 + threading_time + 10
    }
    
    return times


def calculate_garland_weight(flower_count, avg_flower_weight_grams=2):
    """
    Estimate total weight of garland
    
    Returns:
        Weight in grams
    """
    
    flower_weight = flower_count * avg_flower_weight_grams
    thread_weight = 5  # Negligible
    
    total_weight = flower_weight + thread_weight
    
    return total_weight


def calculate_optimal_spacing(flower_diameter_cm, desired_fullness="medium"):
    """
    Calculate optimal spacing based on desired fullness
    
    Args:
        flower_diameter_cm: Flower diameter
        desired_fullness: "sparse", "medium", or "dense"
    
    Returns:
        Recommended spacing in mm
    """
    
    fullness_factors = {
        "sparse": 1.5,    # Space = 1.5x diameter
        "medium": 0.5,    # Space = 0.5x diameter
        "dense": 0.2,     # Space = 0.2x diameter
        "packed": 0.0,    # No space (touching)
    }
    
    factor = fullness_factors.get(desired_fullness, 0.5)
    spacing_cm = flower_diameter_cm * factor
    spacing_mm = spacing_cm * 10
    
    # Ensure minimum spacing
    spacing_mm = max(spacing_mm, 2)
    
    return int(spacing_mm)


def calculate_curve_length(shape, width, height):
    """
    Calculate the actual arc length of a curve
    
    Returns:
        Approximate curve length
    """
    
    if shape == "STRAIGHT":
        return width
    
    elif shape in ["U_SHAPE", "DEEP_U"]:
        # Approximate parabola arc length
        # Using Simpson's rule approximation
        a = width / 2
        b = height if shape == "DEEP_U" else height * 0.6
        
        # Arc length ≈ 2a(1 + 2(b/a)²/3)
        curve_length = 2 * a * (1 + 2 * (b / a)**2 / 3)
        return curve_length
    
    elif shape == "OVAL":
        # Ellipse perimeter approximation (Ramanujan)
        a = width / 2  # Semi-major axis
        b = height / 2  # Semi-minor axis
        
        h = ((a - b)**2) / ((a + b)**2)
        perimeter = math.pi * (a + b) * (1 + 3*h / (10 + math.sqrt(4 - 3*h)))
        return perimeter
    
    elif shape == "VERTICAL":
        return height
    
    elif shape == "HEART":
        # Heart curve approximate perimeter
        return width * 2.5  # Empirical approximation
    
    else:
        return width  # Default


def optimize_garland_design(target_length_cm, target_flower_count, flower_diameter_cm):
    """
    Optimize garland parameters to meet both length and flower count targets
    
    Returns:
        Dictionary with optimized parameters
    """
    
    # Calculate what spacing would achieve the target
    if target_flower_count > 0:
        required_space_per_flower = target_length_cm / target_flower_count
        spacing_cm = required_space_per_flower - flower_diameter_cm
        spacing_mm = max(spacing_cm * 10, 2)  # Ensure minimum 2mm
    else:
        spacing_mm = 5  # Default
    
    # Recalculate actual count with this spacing
    effective_space = flower_diameter_cm + (spacing_mm / 10)
    actual_count = int(target_length_cm / effective_space)
    
    # Determine recommended fullness
    if spacing_mm < 3:
        fullness = "dense"
    elif spacing_mm < 7:
        fullness = "medium"
    else:
        fullness = "sparse"
    
    return {
        "recommended_spacing_mm": int(spacing_mm),
        "actual_flower_count": actual_count,
        "fullness_level": fullness,
        "is_feasible": spacing_mm >= 2 and spacing_mm <= 20
    }


def generate_assembly_guide(flower_count, pattern_type, width_type):
    """
    Generate step-by-step assembly instructions
    
    Returns:
        List of instruction steps
    """
    
    steps = [
        "1. Prepare all materials: flowers, thread, needle, scissors",
        "2. Inspect flowers and remove any damaged petals",
        "3. Cut thread to appropriate length (add 20cm extra)",
        "4. Thread the needle with doubled thread for strength",
    ]
    
    if width_type == "Single Strand":
        steps.extend([
            "5. Start threading flowers from the base of the stem",
            f"6. Follow the {pattern_type} pattern sequence",
            "7. Maintain consistent spacing between flowers",
            "8. Tie secure knots at both ends",
        ])
    else:
        steps.extend([
            "5. Create first strand following pattern",
            "6. Create additional strands",
            "7. Align and pin strands together",
            "8. Ensure uniform spacing across all strands",
            "9. Secure all ends with strong knots",
        ])
    
    steps.extend([
        f"Total flowers needed: {flower_count}",
        "Final step: Inspect and adjust for even distribution"
    ])
    
    return steps