"""
Timeline Manager for Task Timeline Planner
Handles timeline calculations, zoom, and coordinate transformations
"""

from datetime import datetime, timedelta
from typing import List, Tuple
import config
from utils.date_utils import parse_date, get_date_range, is_weekend, format_date


class TimelineManager:
    """Manages timeline calculations and rendering logic"""
    
    def __init__(self):
        """Initialize timeline manager"""
        self.zoom_level = config.TIMELINE['default_zoom']
        self.view_start_date = None
        self.view_end_date = None
        self.scroll_x = 0
        self.scroll_y = 0
        
    def get_slot_width(self) -> int:
        """Get current slot width based on zoom level"""
        return int(config.TIMELINE['base_slot_width'] * self.zoom_level)
        
    def zoom_in(self):
        """Increase zoom level"""
        new_zoom = self.zoom_level + config.TIMELINE['zoom_step']
        self.zoom_level = min(new_zoom, config.TIMELINE['max_zoom'])
        
    def zoom_out(self):
        """Decrease zoom level"""
        new_zoom = self.zoom_level - config.TIMELINE['zoom_step']
        self.zoom_level = max(new_zoom, config.TIMELINE['min_zoom'])
        
    def reset_zoom(self):
        """Reset zoom to default"""
        self.zoom_level = config.TIMELINE['default_zoom']
        
    def date_to_x(self, date_str: str, time_str: str = "AM") -> int:
        """
        Convert date/time to x coordinate
        
        Args:
            date_str: Date string (YYYY-MM-DD)
            time_str: "AM" or "PM"
            
        Returns:
            X coordinate in pixels
        """
        if not self.view_start_date:
            return 0
            
        date = parse_date(date_str)
        start = parse_date(self.view_start_date)
        
        # Calculate days from start
        days = (date - start).days
        
        # Each day has 2 slots (AM and PM)
        slots = days * 2
        if time_str == "PM":
            slots += 1
            
        return slots * self.get_slot_width()
        
    def x_to_date(self, x: int) -> Tuple[str, str]:
        """
        Convert x coordinate to date/time
        
        Args:
            x: X coordinate in pixels
            
        Returns:
            Tuple of (date_str, time_str)
        """
        if not self.view_start_date:
            return ("", "AM")
            
        # Calculate slot number
        slot = x // self.get_slot_width()
        
        # Calculate days and time
        days = slot // 2
        time_str = "PM" if slot % 2 == 1 else "AM"
        
        # Calculate date
        start = parse_date(self.view_start_date)
        date = start + timedelta(days=days)
        
        return (date.strftime(config.DATETIME['date_format']), time_str)
        
    def get_visible_dates(self, canvas_width: int) -> List[Tuple[str, str]]:
        """
        Get list of visible date/time slots
        
        Args:
            canvas_width: Width of canvas in pixels
            
        Returns:
            List of (date_str, time_str) tuples
        """
        if not self.view_start_date:
            return []
            
        visible_slots = (canvas_width // self.get_slot_width()) + 2
        dates = []
        
        start = parse_date(self.view_start_date)
        for i in range(visible_slots):
            days = i // 2
            time_str = "PM" if i % 2 == 1 else "AM"
            date = start + timedelta(days=days)
            dates.append((date.strftime(config.DATETIME['date_format']), time_str))
            
        return dates
        
    def get_timeline_range(self, tasks: List) -> Tuple[str, str]:
        """
        Calculate timeline range from tasks
        
        Args:
            tasks: List of tasks
            
        Returns:
            Tuple of (start_date, end_date)
        """
        if not tasks:
            # Show 30 days before and after today when no tasks
            today = datetime.now()
            return (
                (today - timedelta(days=30)).strftime(config.DATETIME['date_format']),
                (today + timedelta(days=30)).strftime(config.DATETIME['date_format'])
            )
            
        # Find earliest and latest dates
        all_dates = []
        for task in tasks:
            start = task.get_start_date()
            end = task.get_end_date()
            if start:
                all_dates.append(parse_date(start))
            if end:
                all_dates.append(parse_date(end))
                
        if not all_dates:
            today = datetime.now()
            return (
                (today - timedelta(days=30)).strftime(config.DATETIME['date_format']),
                (today + timedelta(days=30)).strftime(config.DATETIME['date_format'])
            )
            
        min_date = min(all_dates)
        max_date = max(all_dates)
        
        # Add more padding for historical view (30 days)
        # Support dates back to 1970-01-01
        min_date = min_date - timedelta(days=30)
        max_date = max_date + timedelta(days=30)
        
        # Ensure we don't go before 1970-01-01
        earliest_date = datetime(1970, 1, 1)
        if min_date < earliest_date:
            min_date = earliest_date
        
        return (
            min_date.strftime(config.DATETIME['date_format']),
            max_date.strftime(config.DATETIME['date_format'])
        )
        
    def get_today_x(self) -> int:
        """Get x coordinate for today's date"""
        today = datetime.now()
        date_str = today.strftime(config.DATETIME['date_format'])
        time_str = "AM" if today.hour < 12 else "PM"
        return self.date_to_x(date_str, time_str)
        
    def is_date_weekend(self, date_str: str) -> bool:
        """Check if date is weekend"""
        date = parse_date(date_str)
        return is_weekend(date)
        
    def get_row_y(self, row_position: int) -> int:
        """
        Get y coordinate for a row
        
        Args:
            row_position: Row index (0-based)
            
        Returns:
            Y coordinate in pixels
        """
        header_height = config.TIMELINE['header_height']
        row_height = config.TIMELINE['row_height']
        row_spacing = config.TIMELINE['row_spacing']
        
        return header_height + row_position * (row_height + row_spacing)
        
    def snap_to_slot(self, x: int) -> int:
        """
        Snap x coordinate to nearest slot boundary
        
        Args:
            x: X coordinate
            
        Returns:
            Snapped x coordinate
        """
        slot_width = self.get_slot_width()
        slot = round(x / slot_width)
        return slot * slot_width
