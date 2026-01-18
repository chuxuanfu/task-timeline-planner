"""
Phase model for Task Timeline Planner
Represents a phase within a task
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid

from .checkpoint import Checkpoint
from .reminder import Reminder


class Phase:
    """Represents a phase in a task"""
    
    def __init__(
        self,
        phase_name: str,
        start_date: str,
        end_date: str,
        start_time: str = "AM",
        end_time: str = "PM",
        color: str = "#4A90E2",
        progress: int = 0,
        priority: str = "Medium",
        urgency: str = "Medium",
        phase_id: Optional[str] = None
    ):
        """
        Initialize a phase
        
        Args:
            phase_name: Name of the phase
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            start_time: "AM" or "PM"
            end_time: "AM" or "PM"
            color: Hex color code for the phase
            progress: Progress percentage (0-100)
            priority: Priority level (High, Medium, Low)
            urgency: Urgency level (High, Medium, Low)
            phase_id: Unique identifier (generated if not provided)
        """
        self.phase_id = phase_id or f"phase_{uuid.uuid4().hex[:8]}"
        self.phase_name = phase_name
        self.start_date = start_date
        self.end_date = end_date
        self.start_time = start_time
        self.end_time = end_time
        self.priority = priority
        self.urgency = urgency
        self.color = color
        self.progress = max(0, min(100, progress))  # Clamp between 0-100
        self.checkpoints: List[Checkpoint] = []
        self.reminders: List[Reminder] = []
        self.deadline = None
        
    def add_checkpoint(self, checkpoint: Checkpoint):
        """Add a checkpoint to this phase"""
        self.checkpoints.append(checkpoint)
        
    def remove_checkpoint(self, checkpoint_id: str) -> bool:
        """Remove a checkpoint by ID"""
        for i, cp in enumerate(self.checkpoints):
            if cp.checkpoint_id == checkpoint_id:
                self.checkpoints.pop(i)
                return True
        return False
        
    def add_reminder(self, reminder: Reminder):
        """Add a reminder to this phase"""
        self.reminders.append(reminder)
        
    def remove_reminder(self, reminder_id: str) -> bool:
        """Remove a reminder by ID"""
        for i, rem in enumerate(self.reminders):
            if rem.reminder_id == reminder_id:
                self.reminders.pop(i)
                return True
        return False
        
    def set_deadline(self, date: str, time: str = "PM", is_critical: bool = False):
        """Set deadline for this phase"""
        self.deadline = {
            'date': date,
            'time': time,
            'is_critical': is_critical
        }
        
    def update_progress(self, progress: int):
        """Update phase progress"""
        self.progress = max(0, min(100, progress))
        
    def validate_dates(self) -> bool:
        """Validate that start date is before end date"""
        try:
            from datetime import datetime
            start = datetime.strptime(self.start_date, '%Y-%m-%d')
            end = datetime.strptime(self.end_date, '%Y-%m-%d')
            return start <= end
        except ValueError:
            return False
            
    def to_dict(self) -> Dict[str, Any]:
        """Convert phase to dictionary"""
        return {
            'phase_id': self.phase_id,
            'phase_name': self.phase_name,
            'color': self.color,
            'priority': self.priority,
            'urgency': self.urgency,
            'start_date': self.start_date,
            'start_time': self.start_time,
            'end_date': self.end_date,
            'end_time': self.end_time,
            'progress': self.progress,
            'checkpoints': [cp.to_dict() for cp in self.checkpoints],
            'reminders': [rem.to_dict() for rem in self.reminders],
            'deadline': self.deadline
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Phase':
        """Create phase from dictionary"""
        phase = cls(
            phase_name=data['phase_name'],
            start_date=data['start_date'],
            end_date=data['end_date'],
            start_time=data.get('start_time', 'AM'),
            end_time=data.get('end_time', 'PM'),
            color=data.get('color', '#4A90E2'),
            progress=data.get('progress', 0),
            priority=data.get('priority', 'Medium'),
            urgency=data.get('urgency', 'Medium'),
            phase_id=data.get('phase_id')
        )
        
        # Load checkpoints
        for cp_data in data.get('checkpoints', []):
            phase.add_checkpoint(Checkpoint.from_dict(cp_data))
            
        # Load reminders
        for rem_data in data.get('reminders', []):
            phase.add_reminder(Reminder.from_dict(rem_data))
            
        # Load deadline
        phase.deadline = data.get('deadline')
        
        return phase
        
    def __repr__(self) -> str:
        return f"Phase({self.phase_name}: {self.start_date} to {self.end_date}, {self.progress}%)"
