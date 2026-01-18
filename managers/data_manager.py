"""
Data Manager for Task Timeline Planner
Handles JSON file operations, auto-save, and backups
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import shutil

import config
from models import Task
from utils.date_utils import get_today


class DataManager:
    """Manages data persistence and file operations"""
    
    def __init__(self, app=None):
        """
        Initialize data manager
        
        Args:
            app: Main application instance
        """
        self.app = app
        self.current_file = None
        self.has_unsaved_changes = False
        self.auto_save_timer = None
        self.backup_dir = Path("data/backups")
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
    def new_project(self) -> Dict[str, Any]:
        """Create a new empty project"""
        return {
            'metadata': {
                'version': config.APP_VERSION,
                'created_date': datetime.now().isoformat(),
                'last_modified': datetime.now().isoformat()
            },
            'timeline_settings': {
                'zoom_level': config.TIMELINE['default_zoom'],
                'view_start_date': get_today(),
                'view_end_date': get_today(),
                'time_slot_width': config.TIMELINE['base_slot_width']
            },
            'tasks': []
        }
        
    def save_to_file(self, filepath: str, tasks: List[Task], timeline_settings: Dict[str, Any]) -> bool:
        """
        Save project to JSON file
        
        Args:
            filepath: Path to save file
            tasks: List of tasks to save
            timeline_settings: Timeline settings dict
            
        Returns:
            True if successful
        """
        try:
            # Create backup if file exists
            if os.path.exists(filepath):
                self.create_backup(filepath)
                
            # Prepare data
            data = {
                'metadata': {
                    'version': config.APP_VERSION,
                    'created_date': datetime.now().isoformat(),
                    'last_modified': datetime.now().isoformat()
                },
                'timeline_settings': timeline_settings,
                'tasks': [task.to_dict() for task in tasks]
            }
            
            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            self.current_file = filepath
            self.has_unsaved_changes = False
            return True
            
        except Exception as e:
            print(f"Error saving file: {e}")
            return False
            
    def load_from_file(self, filepath: str) -> Optional[Dict[str, Any]]:
        """
        Load project from JSON file
        
        Args:
            filepath: Path to load file from
            
        Returns:
            Project data dict or None if error
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Validate data structure
            if not self.validate_data(data):
                print("Invalid data structure")
                return None
                
            self.current_file = filepath
            self.has_unsaved_changes = False
            return data
            
        except Exception as e:
            print(f"Error loading file: {e}")
            return None
            
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate loaded data structure
        
        Args:
            data: Data dict to validate
            
        Returns:
            True if valid
        """
        required_keys = ['metadata', 'timeline_settings', 'tasks']
        return all(key in data for key in required_keys)
        
    def create_backup(self, filepath: str):
        """
        Create timestamped backup of file
        
        Args:
            filepath: Path to file to backup
        """
        try:
            if not os.path.exists(filepath):
                return
                
            # Create backup filename with timestamp
            filename = Path(filepath).stem
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f"{filename}_{timestamp}.backup.json"
            backup_path = self.backup_dir / backup_name
            
            # Copy file to backup
            shutil.copy2(filepath, backup_path)
            
            # Clean old backups (keep only last N)
            self.clean_old_backups()
            
        except Exception as e:
            print(f"Error creating backup: {e}")
            
    def clean_old_backups(self):
        """Remove old backups, keeping only the most recent ones"""
        try:
            backups = sorted(self.backup_dir.glob('*.backup.json'), 
                           key=os.path.getmtime, reverse=True)
            
            # Remove backups beyond max count
            for backup in backups[config.AUTO_SAVE['max_backups']:]:
                backup.unlink()
                
        except Exception as e:
            print(f"Error cleaning backups: {e}")
            
    def setup_auto_save(self):
        """Setup auto-save timer"""
        if not config.AUTO_SAVE['enabled'] or not self.app:
            return
            
        def auto_save():
            if self.has_unsaved_changes and self.current_file:
                print("Auto-saving...")
                self.app.save_file()
            # Schedule next auto-save
            self.auto_save_timer = self.app.after(
                config.AUTO_SAVE['interval'], 
                auto_save
            )
            
        self.auto_save_timer = self.app.after(
            config.AUTO_SAVE['interval'], 
            auto_save
        )
        
    def mark_unsaved_changes(self):
        """Mark that there are unsaved changes"""
        self.has_unsaved_changes = True
        if self.app:
            self.app.update_title()
            
    def parse_tasks_from_data(self, data: Dict[str, Any]) -> List[Task]:
        """
        Parse tasks from loaded data
        
        Args:
            data: Project data dict
            
        Returns:
            List of Task objects
        """
        tasks = []
        for task_data in data.get('tasks', []):
            try:
                task = Task.from_dict(task_data)
                tasks.append(task)
            except Exception as e:
                print(f"Error parsing task: {e}")
                
        return tasks
