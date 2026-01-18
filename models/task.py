"""
Task model for Task Timeline Planner
Represents a task with multiple phases
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid

from .phase import Phase


class Task:
    """Represents a task with multiple phases"""
    
    def __init__(
        self,
        name: str,
        priority: str = "Medium",
        urgency: str = "Medium",
        description: str = "",
        overall_progress: int = 0,
        row_position: int = 0,
        task_id: Optional[str] = None
    ):
        """
        Initialize a task
        
        Args:
            name: Task name
            priority: Priority level (High, Medium, Low)
            urgency: Urgency level (High, Medium, Low)
            description: Task description
            overall_progress: Overall progress percentage (0-100)
            row_position: Vertical position in timeline (0-based)
            task_id: Unique identifier (generated if not provided)
        """
        self.task_id = task_id or f"task_{uuid.uuid4().hex[:8]}"
        self.name = name
        self.priority = priority
        self.urgency = urgency
        self.description = description
        self.overall_progress = max(0, min(100, overall_progress))
        self.row_position = row_position
        self.phases: List[Phase] = []
        self.created_date = datetime.now().isoformat()
        self.modified_date = datetime.now().isoformat()
        self.progress_log: List[Dict[str, Any]] = []
        
    def add_phase(self, phase: Phase):
        """Add a phase to this task"""
        self.phases.append(phase)
        self.update_modified_date()
        
    def remove_phase(self, phase_id: str) -> bool:
        """Remove a phase by ID"""
        for i, phase in enumerate(self.phases):
            if phase.phase_id == phase_id:
                self.phases.pop(i)
                self.update_modified_date()
                return True
        return False
        
    def get_phase(self, phase_id: str) -> Optional[Phase]:
        """Get a phase by ID"""
        for phase in self.phases:
            if phase.phase_id == phase_id:
                return phase
        return None
        
    def update_progress(self, progress: int, notes: str = ""):
        """Update overall task progress"""
        old_progress = self.overall_progress
        self.overall_progress = max(0, min(100, progress))
        
        # Log progress update
        self.progress_log.append({
            'timestamp': datetime.now().isoformat(),
            'old_progress': old_progress,
            'new_progress': self.overall_progress,
            'notes': notes
        })
        
        self.update_modified_date()
        
    def calculate_overall_progress(self) -> int:
        """Calculate overall progress based on phase progress"""
        if not self.phases:
            return 0
            
        total_progress = sum(phase.progress for phase in self.phases)
        return total_progress // len(self.phases)
        
    def get_start_date(self) -> Optional[str]:
        """Get earliest start date from all phases"""
        if not self.phases:
            return None
        return min(phase.start_date for phase in self.phases)
        
    def get_end_date(self) -> Optional[str]:
        """Get latest end date from all phases"""
        if not self.phases:
            return None
        return max(phase.end_date for phase in self.phases)
        
    def update_modified_date(self):
        """Update the modified date to now"""
        self.modified_date = datetime.now().isoformat()
        
    def validate(self) -> tuple[bool, str]:
        """
        Validate task data
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.name or len(self.name.strip()) == 0:
            return False, "Task name cannot be empty"
            
        if len(self.name) > 100:
            return False, "Task name too long (max 100 characters)"
            
        if self.priority not in ['High', 'Medium', 'Low']:
            return False, f"Invalid priority: {self.priority}"
            
        if self.urgency not in ['High', 'Medium', 'Low']:
            return False, f"Invalid urgency: {self.urgency}"
            
        if not 0 <= self.overall_progress <= 100:
            return False, "Progress must be between 0 and 100"
            
        # Validate all phases
        for phase in self.phases:
            if not phase.validate_dates():
                return False, f"Invalid dates in phase: {phase.phase_name}"
                
        return True, ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary"""
        return {
            'task_id': self.task_id,
            'name': self.name,
            'description': self.description,
            'priority': self.priority,
            'urgency': self.urgency,
            'overall_progress': self.overall_progress,
            'row_position': self.row_position,
            'phases': [phase.to_dict() for phase in self.phases],
            'created_date': self.created_date,
            'modified_date': self.modified_date,
            'progress_log': self.progress_log
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary"""
        task = cls(
            name=data['name'],
            priority=data.get('priority', 'Medium'),
            urgency=data.get('urgency', 'Medium'),
            description=data.get('description', ''),
            overall_progress=data.get('overall_progress', 0),
            row_position=data.get('row_position', 0),
            task_id=data.get('task_id')
        )
        
        # Load phases
        for phase_data in data.get('phases', []):
            task.add_phase(Phase.from_dict(phase_data))
            
        # Load metadata
        task.created_date = data.get('created_date', task.created_date)
        task.modified_date = data.get('modified_date', task.modified_date)
        task.progress_log = data.get('progress_log', [])
        
        return task
        
    def __repr__(self) -> str:
        return f"Task({self.name}, {len(self.phases)} phases, {self.overall_progress}%)"
