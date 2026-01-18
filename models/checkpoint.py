"""
Checkpoint model for Task Timeline Planner
Represents a checkpoint within a phase
"""

from datetime import datetime
from typing import Dict, Any, Optional
import uuid


class Checkpoint:
    """Represents a checkpoint in a task phase"""
    
    def __init__(
        self,
        name: str,
        date: str,
        time: str = "AM",
        completed: bool = False,
        notes: str = "",
        checkpoint_id: Optional[str] = None
    ):
        """
        Initialize a checkpoint
        
        Args:
            name: Checkpoint name
            date: Date in YYYY-MM-DD format
            time: "AM" or "PM"
            completed: Whether checkpoint is completed
            notes: Additional notes
            checkpoint_id: Unique identifier (generated if not provided)
        """
        self.checkpoint_id = checkpoint_id or f"cp_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.date = date
        self.time = time
        self.completed = completed
        self.notes = notes
        self.completed_date = None
        
    def mark_completed(self, notes: str = ""):
        """Mark checkpoint as completed"""
        self.completed = True
        self.completed_date = datetime.now().isoformat()
        if notes:
            self.notes = notes
            
    def mark_incomplete(self):
        """Mark checkpoint as incomplete"""
        self.completed = False
        self.completed_date = None
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert checkpoint to dictionary"""
        return {
            'checkpoint_id': self.checkpoint_id,
            'name': self.name,
            'date': self.date,
            'time': self.time,
            'completed': self.completed,
            'notes': self.notes,
            'completed_date': self.completed_date
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Checkpoint':
        """Create checkpoint from dictionary"""
        checkpoint = cls(
            name=data['name'],
            date=data['date'],
            time=data.get('time', 'AM'),
            completed=data.get('completed', False),
            notes=data.get('notes', ''),
            checkpoint_id=data.get('checkpoint_id')
        )
        checkpoint.completed_date = data.get('completed_date')
        return checkpoint
        
    def __repr__(self) -> str:
        status = "✓" if self.completed else "○"
        return f"Checkpoint({status} {self.name} @ {self.date} {self.time})"
