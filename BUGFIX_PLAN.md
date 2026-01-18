# Task Timeline Planner v1.1.0 - Bug Fixes Implementation Plan

## Status: IN PROGRESS

This document tracks the implementation of bug fixes identified in user testing.

---

## Critical Fixes (P0) - PRIORITY 1

### 1. Fix "Jump to Today" Functionality ⏳ IN PROGRESS
**Issue**: Clicking "Today" button doesn't scroll to the red line marker
**Location**: `main.py`, line 593-598
**Current Code**:
```python
def jump_to_today(self):
    today_x = self.timeline_manager.get_today_x()
    canvas_width = self.canvas.winfo_width()
    self.canvas.xview_moveto((today_x - canvas_width // 2) / (today_x + canvas_width))
```

**Fix Required**:
```python
def jump_to_today(self):
    today_x = self.timeline_manager.get_today_x()
    scroll_region = self.canvas.cget('scrollregion').split()
    if scroll_region:
        total_width = float(scroll_region[2])
        canvas_width = self.canvas.winfo_width()
        scroll_pos = max(0, min(1, (today_x - canvas_width / 2) / total_width))
        self.canvas.xview_moveto(scroll_pos)
        self.status_bar.config(text="Jumped to today")
```

### 2. Enable Multiple Phase Addition ⏳ PENDING
**Issue**: Task dialog only allows adding 1 phase
**Location**: `main.py`, lines 468-559 (show_task_dialog method)

**Fix Required**:
- Add scrollable phase list in dialog
- Add "Add Phase" button
- Store phases in a list
- Allow editing/deleting phases
- Load existing phases when editing task

**Implementation**:
1. Create phase list frame with scrollbar
2. Add phase entry form
3. Add "Add Phase" / "Remove Phase" buttons
4. Update save_task() to handle multiple phases

### 3. Fix Task Click-to-Edit ⏳ PENDING
**Issue**: Clicking on task bars doesn't open edit dialog
**Location**: `main.py`, lines 339-351 (on_canvas_click method)

**Current Problem**: Only checks for 'task_' tag, but task names are separate from phase bars

**Fix Required**:
```python
def on_canvas_click(self, event):
    items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
    if items:
        tags = self.canvas.gettags(items[0])
        for tag in tags:
            # Check for task name click
            if tag.startswith('task_'):
                task_id = tag.replace('task_', '')
                task = self.task_manager.get_task_by_id(task_id)
                if task:
                    self.task_manager.selected_task = task
                    self.show_task_dialog(task)
                    return
            # Check for phase click
            elif tag.startswith('phase_'):
                phase_id = tag.replace('phase_', '')
                # Find task containing this phase
                for task in self.task_manager.tasks:
                    for phase in task.phases:
                        if phase.phase_id == phase_id:
                            self.task_manager.selected_task = task
                            self.show_task_dialog(task)
                            return
```

---

## High Priority Fixes (P1) - PRIORITY 2

### 4. Adaptive Text Rendering at Low Zoom ⏳ PENDING
**Issue**: Text overlaps when zoomed out
**Location**: `main.py`, lines 237-254, 314-321

**Fix Required**:
- Only show text when zoom > 0.5
- Show abbreviated text when 0.25 < zoom <= 0.5
- Hide all text when zoom <= 0.25
- Always show critical dates

### 5. Mouse/Trackpad Scrolling ⏳ PENDING
**Issue**: Cannot scroll with mouse/trackpad
**Location**: `main.py`, line 157-158

**Fix Required**:
```python
# Add mouse wheel bindings
self.canvas.bind('<MouseWheel>', self.on_mouse_wheel)
self.canvas.bind('<Shift-MouseWheel>', self.on_shift_mouse_wheel)
# For macOS trackpad
self.canvas.bind('<Button-4>', self.on_mouse_wheel)
self.canvas.bind('<Button-5>', self.on_mouse_wheel)

def on_mouse_wheel(self, event):
    # Vertical scroll
    self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
def on_shift_mouse_wheel(self, event):
    # Horizontal scroll
    self.canvas.xview_scroll(int(-1*(event.delta/120)), "units")
```

### 6. Sticky Task Names Column ⏳ PENDING
**Issue**: Task names scroll away
**Solution**: Create separate fixed canvas for task names on left

**Implementation**:
1. Split canvas into two: fixed left panel + scrollable timeline
2. Left panel shows task names (doesn't scroll horizontally)
3. Synchronize vertical scrolling between panels

### 7. Extended Historical View ⏳ PENDING
**Issue**: Timeline only shows 1 week before today
**Location**: `managers/timeline_manager.py`, lines 115-135

**Fix Required**:
```python
def get_timeline_range(self, tasks):
    if not tasks:
        today = datetime.now()
        # Show 30 days before and after
        return (
            (today - timedelta(days=30)).strftime(config.DATETIME['date_format']),
            (today + timedelta(days=30)).strftime(config.DATETIME['date_format'])
        )
    
    # Find earliest and latest dates
    all_dates = []
    for task in tasks:
        # ... existing code ...
    
    # Add more padding for historical view
    min_date = min_date - timedelta(days=30)  # Changed from 7
    max_date = max_date + timedelta(days=30)  # Changed from 7
```

### 8. Increased Zoom Out Range ⏳ PENDING
**Issue**: Minimum zoom is 25%, need to show longer timelines
**Location**: `config.py`, line 67

**Fix Required**:
```python
TIMELINE = {
    'default_zoom': 1.0,
    'min_zoom': 0.05,  # Changed from 0.25 - allows 20x zoom out
    'max_zoom': 4.0,
    'zoom_step': 0.25,
    # ... rest
}
```

---

## Medium Priority Fixes (P2) - PRIORITY 3

### 9. Add Checkpoint/Reminder UI ⏳ PENDING
**Issue**: No UI to add checkpoints and reminders
**Location**: Phase editor in task dialog

**Implementation**:
1. Add "Checkpoints" section in phase editor
2. Add "Reminders" section in phase editor
3. Create add/edit/delete buttons for each
4. Show list of existing checkpoints/reminders

### 10. Color Picker Implementation ⏳ PENDING
**Issue**: Limited color options, need custom colors
**Location**: Phase editor in task dialog

**Implementation**:
```python
from tkinter import colorchooser

def choose_color(self):
    color = colorchooser.askcolor(title="Choose Phase Color")
    if color[1]:  # color[1] is hex string
        return color[1]
```

---

## Low Priority (P3) - FUTURE

### 11. Apple Liquid Glass UI Redesign ⏳ FUTURE
**Issue**: Style not modern enough
**Scope**: Complete UI redesign

**Research Needed**:
- Apple Liquid Glass design patterns
- Frosted glass effects in Tkinter
- Blur and transparency
- Modern macOS color schemes

**Potential Approach**:
- May require switching to PyQt or custom rendering
- Tkinter has limited support for advanced effects
- Consider using PIL for custom graphics

---

## Implementation Order

### Sprint 1 (Critical Fixes)
1. ✅ Document all issues in PROGRESS.md
2. ⏳ Fix jump_to_today scrolling
3. ⏳ Enable multiple phase addition
4. ⏳ Fix task click-to-edit

### Sprint 2 (High Priority UX)
5. ⏳ Add mouse/trackpad scrolling
6. ⏳ Implement adaptive text rendering
7. ⏳ Extend historical view range
8. ⏳ Increase zoom out range

### Sprint 3 (Feature Completion)
9. ⏳ Create sticky task names column
10. ⏳ Add checkpoint/reminder UI
11. ⏳ Implement color picker

### Sprint 4 (Polish)
12. ⏳ UI refinements
13. ⏳ Performance optimization
14. ⏳ Testing and bug fixes

---

## Testing Checklist

After each fix:
- [ ] Test on macOS
- [ ] Verify no regressions
- [ ] Update PROGRESS.md
- [ ] Test with sample data
- [ ] Test with empty project
- [ ] Test with large dataset (50+ tasks)

---

## Notes

- All fixes should maintain backward compatibility with existing JSON files
- Performance must not degrade with fixes
- Each fix should be tested independently
- Document any breaking changes

---

**Last Updated**: 2026-01-17
**Next Review**: After Sprint 1 completion
