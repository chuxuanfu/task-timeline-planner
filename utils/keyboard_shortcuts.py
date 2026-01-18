"""
Keyboard shortcut handler for Task Timeline Planner
"""

import config


class KeyboardShortcutHandler:
    """Handles keyboard shortcuts for the application"""
    
    def __init__(self, app):
        """
        Initialize keyboard shortcut handler
        
        Args:
            app: Main application instance
        """
        self.app = app
        self.shortcuts = config.SHORTCUTS
        
    def setup_shortcuts(self):
        """Bind all keyboard shortcuts to the application"""
        # File operations
        self.app.bind(self.shortcuts['new_task'], lambda e: self.app.new_task())
        self.app.bind(self.shortcuts['open_file'], lambda e: self.app.open_file())
        self.app.bind(self.shortcuts['save'], lambda e: self.app.save_file())
        self.app.bind(self.shortcuts['save_as'], lambda e: self.app.save_file_as())
        self.app.bind(self.shortcuts['quit'], lambda e: self.app.quit_app())
        
        # Edit operations
        self.app.bind(self.shortcuts['undo'], lambda e: self.app.undo())
        self.app.bind(self.shortcuts['redo'], lambda e: self.app.redo())
        self.app.bind(self.shortcuts['redo_alt'], lambda e: self.app.redo())
        self.app.bind(self.shortcuts['delete'], lambda e: self.app.delete_selected_task())
        
        # View operations
        self.app.bind(self.shortcuts['zoom_in'], lambda e: self.app.zoom_in())
        self.app.bind(self.shortcuts['zoom_out'], lambda e: self.app.zoom_out())
        self.app.bind(self.shortcuts['zoom_reset'], lambda e: self.app.zoom_reset())
        self.app.bind(self.shortcuts['jump_to_today'], lambda e: self.app.jump_to_today())
        self.app.bind(self.shortcuts['search'], lambda e: self.app.focus_search())
        
    def get_shortcut_display(self, action: str) -> str:
        """
        Get display string for a shortcut
        
        Args:
            action: Action name (e.g., 'new_task')
            
        Returns:
            Display string (e.g., 'Cmd+N')
        """
        shortcut = self.shortcuts.get(action, '')
        # Convert tkinter format to display format
        display = shortcut.replace('<Command-', 'Cmd+')
        display = display.replace('<Shift-', 'Shift+')
        display = display.replace('<Control-', 'Ctrl+')
        display = display.replace('>', '')
        display = display.replace('plus', '+')
        display = display.replace('minus', '-')
        return display.upper()
