"""
Reminder model for Task Timeline Planner
Represents a reminder within a phase
"""

from datetime import datetime
from typing import Dict, Any, Optional
import uuid


class Reminder:
    """Represents a reminder in a task phase"""
    
    def __init__(
        self,
        name: str,
        date: str,
        time: str = "AM",
        triggered: bool = False,
        notes: str = "",
        reminder_id: Optional[str] = None
    ):
        """
        Initialize a reminder
        
        Args:
            name: Reminder name
            date: Date in YYYY-MM-DD format
            time: "AM" or "PM"
            triggered: Whether reminder has been triggered
            notes: Additional notes
            reminder_id: Unique identifier (generated if not provided)
        """
        self.reminder_id = reminder_id or f"rem_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.date = date
        self.time = time
        self.triggered = triggered
        self.notes = notes
        self.triggered_date = None
        
    def trigger(self):
        """Mark reminder as triggered"""
        self.triggered = True
        self.triggered_date = datetime.now().isoformat()
        
    def reset(self):
        """Reset reminder to untriggered state"""
        self.triggered = False
        self.triggered_date = None
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert reminder to dictionary"""
        return {
            'reminder_id': self.reminder_id,
            'name': self.name,
            'date': self.date,
            'time': self.time,
            'triggered': self.triggered,
            'notes': self.notes,
            'triggered_date': self.triggered_date
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Reminder':
        """Create reminder from dictionary"""
        reminder = cls(
            name=data['name'],
            date=data['date'],
            time=data.get('time', 'AM'),
            triggered=data.get('triggered', False),
            notes=data.get('notes', ''),
            reminder_id=data.get('reminder_id')
        )
        reminder.triggered_date = data.get('triggered_date')
        return reminder
        
    def __repr__(self) -> str:
        status = "🔔" if not self.triggered else "✓"
        return f"Reminder({status} {self.name} @ {self.date} {self.time})"
