"""
Color utility functions for Task Timeline Planner
"""

from typing import Tuple


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """
    Convert hex color to RGB tuple
    
    Args:
        hex_color: Hex color string (e.g., '#4A90E2' or '4A90E2')
        
    Returns:
        RGB tuple (r, g, b) with values 0-255
    """
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """
    Convert RGB to hex color
    
    Args:
        r: Red value (0-255)
        g: Green value (0-255)
        b: Blue value (0-255)
        
    Returns:
        Hex color string with # prefix
    """
    return f'#{r:02x}{g:02x}{b:02x}'


def lighten_color(hex_color: str, factor: float = 0.2) -> str:
    """
    Lighten a color by a factor
    
    Args:
        hex_color: Hex color string
        factor: Lightening factor (0.0 to 1.0)
        
    Returns:
        Lightened hex color string
    """
    r, g, b = hex_to_rgb(hex_color)
    
    # Lighten by moving towards white (255)
    r = int(r + (255 - r) * factor)
    g = int(g + (255 - g) * factor)
    b = int(b + (255 - b) * factor)
    
    # Clamp values
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    
    return rgb_to_hex(r, g, b)


def darken_color(hex_color: str, factor: float = 0.2) -> str:
    """
    Darken a color by a factor
    
    Args:
        hex_color: Hex color string
        factor: Darkening factor (0.0 to 1.0)
        
    Returns:
        Darkened hex color string
    """
    r, g, b = hex_to_rgb(hex_color)
    
    # Darken by moving towards black (0)
    r = int(r * (1 - factor))
    g = int(g * (1 - factor))
    b = int(b * (1 - factor))
    
    # Clamp values
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    
    return rgb_to_hex(r, g, b)


def get_contrast_color(hex_color: str) -> str:
    """
    Get contrasting color (black or white) for text on colored background
    
    Args:
        hex_color: Background hex color string
        
    Returns:
        '#FFFFFF' (white) or '#000000' (black)
    """
    r, g, b = hex_to_rgb(hex_color)
    
    # Calculate relative luminance
    # Formula from WCAG 2.0
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    
    # Return white for dark backgrounds, black for light backgrounds
    return '#FFFFFF' if luminance < 0.5 else '#000000'


def blend_colors(color1: str, color2: str, ratio: float = 0.5) -> str:
    """
    Blend two colors together
    
    Args:
        color1: First hex color
        color2: Second hex color
        ratio: Blend ratio (0.0 = all color1, 1.0 = all color2)
        
    Returns:
        Blended hex color
    """
    r1, g1, b1 = hex_to_rgb(color1)
    r2, g2, b2 = hex_to_rgb(color2)
    
    r = int(r1 * (1 - ratio) + r2 * ratio)
    g = int(g1 * (1 - ratio) + g2 * ratio)
    b = int(b1 * (1 - ratio) + b2 * ratio)
    
    return rgb_to_hex(r, g, b)


def adjust_alpha(hex_color: str, alpha: float) -> str:
    """
    Convert hex color to rgba format string for tkinter
    
    Args:
        hex_color: Hex color string
        alpha: Alpha value (0.0 to 1.0)
        
    Returns:
        Color string suitable for tkinter
    """
    # Note: tkinter doesn't support rgba directly in most cases
    # This is a helper for future use or for canvas operations
    r, g, b = hex_to_rgb(hex_color)
    return f'rgba({r}, {g}, {b}, {alpha})'


def is_valid_hex_color(hex_color: str) -> bool:
    """
    Check if string is a valid hex color
    
    Args:
        hex_color: String to validate
        
    Returns:
        True if valid hex color
    """
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6:
        return False
    try:
        int(hex_color, 16)
        return True
    except ValueError:
        return False


def get_color_by_priority_urgency(priority: str, urgency: str) -> str:
    """
    Get phase color based on task priority and urgency
    
    Color mapping based on priority × urgency score:
    - 9 (High × High): Black - Most critical
    - 6 (High × Medium or Medium × High): Red - Very urgent
    - 4 (Medium × Medium): Orange - Urgent
    - 3 (High × Low or Low × High): Yellow - Moderate
    - 2 (Medium × Low or Low × Medium): Green - Low priority
    - 1 (Low × Low): Light Grey - Least critical
    
    Args:
        priority: Task priority ('High', 'Medium', or 'Low')
        urgency: Task urgency ('High', 'Medium', or 'Low')
        
    Returns:
        Hex color string for the phase
    """
    import config
    
    # Get priority and urgency levels
    priority_level = config.TASK['priority_levels'].get(priority, 2)
    urgency_level = config.TASK['urgency_levels'].get(urgency, 2)
    
    # Calculate score
    score = priority_level * urgency_level
    
    # Get color from mapping
    color = config.TASK['priority_urgency_colors'].get(score, '#4A90E2')
    
    return color
