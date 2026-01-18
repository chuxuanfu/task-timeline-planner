"""
Validation utility functions for Task Timeline Planner
"""

from datetime import datetime
import re
import config


def validate_date(date_str: str) -> tuple[bool, str]:
    """
    Validate date string
    
    Args:
        date_str: Date string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not date_str:
        return False, "Date cannot be empty"
        
    try:
        datetime.strptime(date_str, config.DATETIME['date_format'])
        return True, ""
    except ValueError:
        return False, f"Invalid date format. Expected YYYY-MM-DD, got: {date_str}"


def validate_progress(progress: int) -> tuple[bool, str]:
    """
    Validate progress value
    
    Args:
        progress: Progress percentage
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(progress, int):
        return False, "Progress must be an integer"
        
    if progress < config.VALIDATION['min_progress']:
        return False, f"Progress cannot be less than {config.VALIDATION['min_progress']}"
        
    if progress > config.VALIDATION['max_progress']:
        return False, f"Progress cannot be greater than {config.VALIDATION['max_progress']}"
        
    return True, ""


def validate_task_name(name: str) -> tuple[bool, str]:
    """
    Validate task name
    
    Args:
        name: Task name to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or len(name.strip()) == 0:
        return False, "Task name cannot be empty"
        
    if len(name) > config.VALIDATION['max_task_name_length']:
        return False, f"Task name too long (max {config.VALIDATION['max_task_name_length']} characters)"
        
    return True, ""


def validate_description(description: str) -> tuple[bool, str]:
    """
    Validate description
    
    Args:
        description: Description to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if len(description) > config.VALIDATION['max_description_length']:
        return False, f"Description too long (max {config.VALIDATION['max_description_length']} characters)"
        
    return True, ""


def validate_phase_name(name: str) -> tuple[bool, str]:
    """
    Validate phase name
    
    Args:
        name: Phase name to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or len(name.strip()) == 0:
        return False, "Phase name cannot be empty"
        
    if len(name) > config.VALIDATION['max_phase_name_length']:
        return False, f"Phase name too long (max {config.VALIDATION['max_phase_name_length']} characters)"
        
    return True, ""


def validate_checkpoint_name(name: str) -> tuple[bool, str]:
    """
    Validate checkpoint name
    
    Args:
        name: Checkpoint name to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or len(name.strip()) == 0:
        return False, "Checkpoint name cannot be empty"
        
    if len(name) > config.VALIDATION['max_checkpoint_name_length']:
        return False, f"Checkpoint name too long (max {config.VALIDATION['max_checkpoint_name_length']} characters)"
        
    return True, ""


def validate_color(color: str) -> tuple[bool, str]:
    """
    Validate hex color string
    
    Args:
        color: Hex color string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not color:
        return False, "Color cannot be empty"
        
    # Check if it's a valid hex color
    hex_pattern = r'^#?[0-9A-Fa-f]{6}$'
    if not re.match(hex_pattern, color):
        return False, f"Invalid hex color format: {color}"
        
    return True, ""


def validate_priority(priority: str) -> tuple[bool, str]:
    """
    Validate priority value
    
    Args:
        priority: Priority string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if priority not in config.TASK['priorities']:
        return False, f"Invalid priority. Must be one of: {', '.join(config.TASK['priorities'])}"
        
    return True, ""


def validate_urgency(urgency: str) -> tuple[bool, str]:
    """
    Validate urgency value
    
    Args:
        urgency: Urgency string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if urgency not in config.TASK['urgencies']:
        return False, f"Invalid urgency. Must be one of: {', '.join(config.TASK['urgencies'])}"
        
    return True, ""


def validate_time_slot(time_slot: str) -> tuple[bool, str]:
    """
    Validate time slot (AM/PM)
    
    Args:
        time_slot: Time slot string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if time_slot not in ['AM', 'PM']:
        return False, f"Invalid time slot. Must be 'AM' or 'PM', got: {time_slot}"
        
    return True, ""


def validate_date_range(start_date: str, end_date: str) -> tuple[bool, str]:
    """
    Validate that start date is before or equal to end date
    
    Args:
        start_date: Start date string
        end_date: End date string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # First validate individual dates
    valid, msg = validate_date(start_date)
    if not valid:
        return False, f"Invalid start date: {msg}"
        
    valid, msg = validate_date(end_date)
    if not valid:
        return False, f"Invalid end date: {msg}"
        
    # Check order
    try:
        start = datetime.strptime(start_date, config.DATETIME['date_format'])
        end = datetime.strptime(end_date, config.DATETIME['date_format'])
        
        if start > end:
            return False, "Start date must be before or equal to end date"
            
        return True, ""
    except ValueError as e:
        return False, f"Date validation error: {str(e)}"
