"""
Date utility functions for Task Timeline Planner
"""

from datetime import datetime, timedelta
from typing import List, Tuple
from dateutil import parser as date_parser
import config


def parse_date(date_str: str) -> datetime:
    """
    Parse a date string into datetime object
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        datetime object
    """
    try:
        return datetime.strptime(date_str, config.DATETIME['date_format'])
    except ValueError:
        # Try flexible parsing
        return date_parser.parse(date_str)


def format_date(date: datetime, format_type: str = 'display') -> str:
    """
    Format datetime object to string
    
    Args:
        date: datetime object
        format_type: 'display', 'date', 'time', or 'datetime'
        
    Returns:
        Formatted date string
    """
    formats = {
        'display': config.DATETIME['display_date_format'],
        'date': config.DATETIME['date_format'],
        'time': config.DATETIME['time_format'],
        'datetime': config.DATETIME['datetime_format']
    }
    return date.strftime(formats.get(format_type, formats['display']))


def get_date_range(start_date: str, end_date: str) -> List[datetime]:
    """
    Get list of dates between start and end (inclusive)
    
    Args:
        start_date: Start date string
        end_date: End date string
        
    Returns:
        List of datetime objects
    """
    start = parse_date(start_date)
    end = parse_date(end_date)
    
    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current += timedelta(days=1)
        
    return dates


def is_weekend(date: datetime) -> bool:
    """
    Check if date is a weekend (Saturday or Sunday)
    
    Args:
        date: datetime object
        
    Returns:
        True if weekend, False otherwise
    """
    return date.weekday() in [5, 6]  # 5=Saturday, 6=Sunday


def get_day_name(date: datetime) -> str:
    """
    Get day name (e.g., 'Monday')
    
    Args:
        date: datetime object
        
    Returns:
        Day name string
    """
    return date.strftime('%A')


def date_to_datetime(date_str: str, time_str: str = "AM") -> datetime:
    """
    Convert date string and time (AM/PM) to datetime
    
    Args:
        date_str: Date string in YYYY-MM-DD format
        time_str: "AM" or "PM"
        
    Returns:
        datetime object
    """
    date = parse_date(date_str)
    if time_str == "PM":
        date = date.replace(hour=12)
    return date


def add_days(date_str: str, days: int) -> str:
    """
    Add days to a date
    
    Args:
        date_str: Date string
        days: Number of days to add (can be negative)
        
    Returns:
        New date string
    """
    date = parse_date(date_str)
    new_date = date + timedelta(days=days)
    return new_date.strftime(config.DATETIME['date_format'])


def days_between(start_date: str, end_date: str) -> int:
    """
    Calculate number of days between two dates
    
    Args:
        start_date: Start date string
        end_date: End date string
        
    Returns:
        Number of days
    """
    start = parse_date(start_date)
    end = parse_date(end_date)
    return (end - start).days


def get_today() -> str:
    """Get today's date as string"""
    return datetime.now().strftime(config.DATETIME['date_format'])


def get_current_time_slot() -> str:
    """Get current time slot (AM or PM)"""
    hour = datetime.now().hour
    return "AM" if hour < 12 else "PM"


def is_past_date(date_str: str, time_str: str = "PM") -> bool:
    """
    Check if date/time is in the past
    
    Args:
        date_str: Date string
        time_str: "AM" or "PM"
        
    Returns:
        True if in the past
    """
    date = date_to_datetime(date_str, time_str)
    now = datetime.now()
    return date < now


def get_week_start(date: datetime) -> datetime:
    """Get the start of the week (Monday) for a given date"""
    return date - timedelta(days=date.weekday())


def get_month_start(date: datetime) -> datetime:
    """Get the start of the month for a given date"""
    return date.replace(day=1)
