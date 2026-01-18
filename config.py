"""
Configuration constants for Task Timeline Planner
"""

# Application Info
APP_NAME = "Tasks"
APP_VERSION = "1.1.0"
APP_AUTHOR = "Task Timeline Team"

# Window Settings
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 1000
MIN_WINDOW_HEIGHT = 600

# Colors
COLORS = {
    # Backgrounds
    'bg_primary': '#FFFFFF',
    'bg_secondary': '#F5F5F5',
    'bg_dark': '#2B2B2B',
    'bg_hover': '#E8F4FD',
    
    # Text
    'text_primary': '#333333',
    'text_secondary': '#666666',
    'text_light': '#FFFFFF',
    'text_disabled': '#AAAAAA',
    
    # Accents
    'accent_blue': '#4A90E2',
    'accent_green': '#7ED321',
    'accent_orange': '#F5A623',
    'accent_red': '#FF6B6B',
    'accent_purple': '#9B59B6',
    
    # UI Elements
    'border': '#E0E0E0',
    'border_dark': '#CCCCCC',
    'today_marker': '#FF6B6B',
    'weekend_bg': '#F9F9F9',
    'weekend_bg_dark': '#F5F5F5',
    
    # Task Priority Colors
    'priority_high': '#FF6B6B',
    'priority_medium': '#F5A623',
    'priority_low': '#7ED321',
    
    # Task Urgency Colors
    'urgency_high': '#E74C3C',
    'urgency_medium': '#F39C12',
    'urgency_low': '#3498DB',
    
    # Phase Default Colors
    'phase_default': ['#4A90E2', '#7ED321', '#F5A623', '#9B59B6', '#E74C3C', '#3498DB'],
}

# Fonts
FONTS = {
    'header': ('SF Pro', 14, 'bold'),
    'subheader': ('SF Pro', 13, 'bold'),
    'normal': ('SF Pro', 12),
    'small': ('SF Pro', 10),
    'tiny': ('SF Pro', 9),
}

# Timeline Settings
TIMELINE = {
    'default_zoom': 1.0,
    'min_zoom': 0.05,  # Changed from 0.25 - allows 20x zoom out
    'max_zoom': 4.0,
    'zoom_step': 0.25,
    'base_slot_width': 100,  # pixels per AM/PM slot at zoom 1.0
    'row_height': 60,
    'row_spacing': 10,
    'header_height': 80,
    'grid_line_width': 1,
    'task_bar_height': 40,
    'marker_size': 8,
}

# Auto-save Settings
AUTO_SAVE = {
    'enabled': True,
    'interval': 300000,  # 5 minutes in milliseconds
    'max_backups': 5,
}

# Undo/Redo Settings
UNDO_REDO = {
    'max_levels': 50,
}

# File Settings
FILE = {
    'default_extension': '.json',
    'backup_extension': '.backup.json',
    'default_filename': 'untitled_project.json',
}

# Date/Time Settings
DATETIME = {
    'date_format': '%Y-%m-%d',
    'time_format': '%H:%M',
    'datetime_format': '%Y-%m-%d %H:%M:%S',
    'display_date_format': '%m-%d-%Y %A',  # 01-16-2026 Friday
}

# Export Settings
EXPORT = {
    'png_dpi': 300,
    'pdf_page_size': 'A4',
    'pdf_orientation': 'landscape',
}

# Keyboard Shortcuts
SHORTCUTS = {
    # File operations
    'new_task': '<Command-n>',
    'open_file': '<Command-o>',
    'save': '<Command-s>',
    'save_as': '<Command-Shift-s>',
    'close': '<Command-w>',
    'quit': '<Command-q>',
    
    # Edit operations
    'undo': '<Command-z>',
    'redo': '<Command-Shift-z>',
    'redo_alt': '<Command-y>',
    'copy': '<Command-c>',
    'paste': '<Command-v>',
    'cut': '<Command-x>',
    'delete': '<Delete>',
    
    # View operations
    'zoom_in': '<Command-plus>',
    'zoom_out': '<Command-minus>',
    'zoom_reset': '<Command-0>',
    'jump_to_today': '<Command-t>',
    'search': '<Command-f>',
    
    # Navigation
    'arrow_up': '<Up>',
    'arrow_down': '<Down>',
    'arrow_left': '<Left>',
    'arrow_right': '<Right>',
    'select': '<space>',
    'edit': '<Return>',
    'cancel': '<Escape>',
}

# Task Settings
TASK = {
    'priorities': ['High', 'Medium', 'Low'],
    'urgencies': ['High', 'Medium', 'Low'],
    'default_priority': 'Medium',
    'default_urgency': 'Medium',
    'default_progress': 0,
    
    # Priority levels (for color calculation)
    'priority_levels': {
        'High': 3,
        'Medium': 2,
        'Low': 1,
    },
    
    # Urgency levels (for color calculation)
    'urgency_levels': {
        'High': 3,
        'Medium': 2,
        'Low': 1,
    },
    
    # Color mapping based on priority × urgency
    # Score = priority_level × urgency_level
    # Possible scores: 1, 2, 3, 4, 6, 9
    'priority_urgency_colors': {
        9: '#000000',    # High × High = 9 → Black (most critical)
        6: '#D32F2F',    # High × Medium or Medium × High = 6 → Red (very urgent)
        4: '#FF6F00',    # Medium × Medium = 4 → Orange (urgent)
        3: '#FBC02D',    # High × Low or Low × High = 3 → Yellow (moderate)
        2: '#388E3C',    # Medium × Low or Low × Medium = 2 → Green (low priority)
        1: '#BDBDBD',    # Low × Low = 1 → Light Grey (least critical)
    },
}

# Validation Rules
VALIDATION = {
    'max_task_name_length': 100,
    'max_description_length': 500,
    'max_phase_name_length': 50,
    'max_checkpoint_name_length': 50,
    'min_progress': 0,
    'max_progress': 100,
}
