"""
Task Manager for Task Timeline Planner
Handles task CRUD operations and undo/redo
"""

from typing import List, Optional
from models import Task, Phase
import config


class Command:
    """Base command class for undo/redo"""
    def execute(self):
        pass
    
    def undo(self):
        pass


class AddTaskCommand(Command):
    """Command to add a task"""
    def __init__(self, task_manager, task):
        self.task_manager = task_manager
        self.task = task
        
    def execute(self):
        self.task_manager.tasks.append(self.task)
        
    def undo(self):
        self.task_manager.tasks.remove(self.task)


class DeleteTaskCommand(Command):
    """Command to delete a task"""
    def __init__(self, task_manager, task):
        self.task_manager = task_manager
        self.task = task
        self.index = task_manager.tasks.index(task)
        
    def execute(self):
        self.task_manager.tasks.remove(self.task)
        
    def undo(self):
        self.task_manager.tasks.insert(self.index, self.task)


class TaskManager:
    """Manages tasks and undo/redo operations"""
    
    def __init__(self):
        """Initialize task manager"""
        self.tasks: List[Task] = []
        self.undo_stack: List[Command] = []
        self.redo_stack: List[Command] = []
        self.max_undo_levels = config.UNDO_REDO['max_levels']
        self.selected_task: Optional[Task] = None
        
    def add_task(self, task: Task, add_to_undo=True):
        """
        Add a task
        
        Args:
            task: Task to add
            add_to_undo: Whether to add to undo stack
        """
        if add_to_undo:
            command = AddTaskCommand(self, task)
            self.execute_command(command)
        else:
            self.tasks.append(task)
            
    def remove_task(self, task: Task, add_to_undo=True):
        """
        Remove a task
        
        Args:
            task: Task to remove
            add_to_undo: Whether to add to undo stack
        """
        if add_to_undo:
            command = DeleteTaskCommand(self, task)
            self.execute_command(command)
        else:
            self.tasks.remove(task)
            
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None
        
    def execute_command(self, command: Command):
        """Execute a command and add to undo stack"""
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()
        
        # Limit undo stack size
        if len(self.undo_stack) > self.max_undo_levels:
            self.undo_stack.pop(0)
            
    def undo(self) -> bool:
        """Undo last command"""
        if not self.undo_stack:
            return False
            
        command = self.undo_stack.pop()
        command.undo()
        self.redo_stack.append(command)
        return True
        
    def redo(self) -> bool:
        """Redo last undone command"""
        if not self.redo_stack:
            return False
            
        command = self.redo_stack.pop()
        command.execute()
        self.undo_stack.append(command)
        return True
        
    def can_undo(self) -> bool:
        """Check if undo is available"""
        return len(self.undo_stack) > 0
        
    def can_redo(self) -> bool:
        """Check if redo is available"""
        return len(self.redo_stack) > 0
        
    def clear_tasks(self):
        """Clear all tasks"""
        self.tasks.clear()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.selected_task = None
        
    def get_tasks_sorted(self) -> List[Task]:
        """Get tasks sorted by row position"""
        return sorted(self.tasks, key=lambda t: t.row_position)
        
    def filter_tasks(self, priority=None, urgency=None, search_query=None) -> List[Task]:
        """
        Filter tasks by criteria
        
        Args:
            priority: Priority filter
            urgency: Urgency filter
            search_query: Search query string
            
        Returns:
            Filtered list of tasks
        """
        filtered = self.tasks.copy()
        
        if priority:
            filtered = [t for t in filtered if t.priority == priority]
            
        if urgency:
            filtered = [t for t in filtered if t.urgency == urgency]
            
        if search_query:
            query = search_query.lower()
            filtered = [t for t in filtered if 
                       query in t.name.lower() or 
                       query in t.description.lower()]
                       
        return filtered
