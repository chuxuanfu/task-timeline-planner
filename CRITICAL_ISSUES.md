# Critical Issues - Task Timeline Planner v1.1.0

**Date**: 2026-01-17
**Status**: NEEDS IMMEDIATE ATTENTION

---

## 🔴 CRITICAL ISSUE #1: Sticky Header and Task Names

### Problem
- Timeline header scrolls away horizontally
- Task names scroll away horizontally
- Makes navigation impossible when scrolled

### Required Solution
Complete UI restructuring with 3 separate canvases:

```
┌─────────────┬──────────────────────────────┐
│   CORNER    │      HEADER (sticky)         │
│   (fixed)   │   (scrolls horizontally)     │
├─────────────┼──────────────────────────────┤
│  TASK NAMES │      TIMELINE                │
│  (sticky)   │   (scrolls both directions)  │
│  (scrolls   │                              │
│  vertically)│                              │
└─────────────┴──────────────────────────────┘
```

### Implementation Required

**File**: `main.py`, `create_main_layout()` method

```python
def create_main_layout(self):
    """Create main layout with sticky headers"""
    main_frame = ttk.Frame(self)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    # Top row: corner + header
    top_frame = ttk.Frame(main_frame)
    top_frame.pack(side=tk.TOP, fill=tk.X)
    
    # Corner canvas (fixed)
    self.corner_canvas = tk.Canvas(top_frame, width=200, height=80, bg='#F5F5F5')
    self.corner_canvas.pack(side=tk.LEFT)
    
    # Header canvas (scrolls horizontally only)
    header_frame = ttk.Frame(top_frame)
    header_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    h_scrollbar_header = ttk.Scrollbar(header_frame, orient=tk.HORIZONTAL)
    self.header_canvas = tk.Canvas(header_frame, height=80, bg='#F5F5F5',
                                   xscrollcommand=h_scrollbar_header.set)
    h_scrollbar_header.pack(side=tk.BOTTOM, fill=tk.X)
    self.header_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    
    # Bottom row: task names + timeline
    bottom_frame = ttk.Frame(main_frame)
    bottom_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    
    # Task names canvas (scrolls vertically only)
    task_frame = ttk.Frame(bottom_frame)
    task_frame.pack(side=tk.LEFT, fill=tk.Y)
    
    v_scrollbar_tasks = ttk.Scrollbar(task_frame, orient=tk.VERTICAL)
    self.task_canvas = tk.Canvas(task_frame, width=200, bg='white',
                                 yscrollcommand=v_scrollbar_tasks.set)
    v_scrollbar_tasks.pack(side=tk.RIGHT, fill=tk.Y)
    self.task_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    # Timeline canvas (scrolls both directions)
    timeline_frame = ttk.Frame(bottom_frame)
    timeline_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    h_scrollbar = ttk.Scrollbar(timeline_frame, orient=tk.HORIZONTAL)
    v_scrollbar = ttk.Scrollbar(timeline_frame, orient=tk.VERTICAL)
    
    self.canvas = tk.Canvas(timeline_frame, bg='white',
                           xscrollcommand=h_scrollbar.set,
                           yscrollcommand=v_scrollbar.set)
    
    h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
    v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    # Synchronize scrolling
    h_scrollbar.config(command=self.sync_horizontal_scroll)
    v_scrollbar.config(command=self.sync_vertical_scroll)
    
def sync_horizontal_scroll(self, *args):
    """Synchronize horizontal scrolling between header and timeline"""
    self.canvas.xview(*args)
    self.header_canvas.xview(*args)
    
def sync_vertical_scroll(self, *args):
    """Synchronize vertical scrolling between task names and timeline"""
    self.canvas.yview(*args)
    self.task_canvas.yview(*args)
```

### Drawing Methods to Update

1. **draw_timeline_header()** - Draw to `self.header_canvas` instead
2. **draw_task()** - Split into:
   - `draw_task_name()` - Draw to `self.task_canvas`
   - `draw_task_phases()` - Draw to `self.canvas`
3. **draw_corner()** - New method for corner canvas

### Estimated Effort
- **Time**: 2-3 hours
- **Lines Changed**: ~200
- **Complexity**: High (major refactoring)

---

## 🔴 CRITICAL ISSUE #2: Click-to-Edit Not Working

### Problem
Clicking on task names and phase bars doesn't open edit dialog

### Debugging Steps

1. **Add debug logging**:
```python
def on_canvas_click(self, event):
    canvas_x = self.canvas.canvasx(event.x)
    canvas_y = self.canvas.canvasy(event.y)
    
    print(f"Click at: ({event.x}, {event.y}) -> Canvas: ({canvas_x}, {canvas_y})")
    
    items = self.canvas.find_overlapping(canvas_x, canvas_y, canvas_x, canvas_y)
    print(f"Found {len(items)} items: {items}")
    
    if items:
        for item in items:
            tags = self.canvas.gettags(item)
            print(f"Item {item} tags: {tags}")
            # ... rest of code
```

2. **Check if tags are being set correctly**:
```python
# In draw_task()
print(f"Creating task text with tag: task_{task.task_id}")

# In draw_phase()
print(f"Creating phase rect with tag: phase_{phase.phase_id}")
```

3. **Verify task_manager.get_task_by_id() works**:
```python
# In on_canvas_click()
task = self.task_manager.get_task_by_id(task_id)
print(f"Found task: {task.name if task else 'None'}")
```

### Potential Issues
- Tags not being applied correctly
- Canvas coordinate conversion wrong
- Event not reaching handler
- Items being drawn but not clickable (z-order issue)

### Quick Fix to Try
```python
# Make click area larger
items = self.canvas.find_overlapping(
    canvas_x - 5, canvas_y - 5, 
    canvas_x + 5, canvas_y + 5
)
```

---

## 🔴 ISSUE #3: Timeline Header Disappears

### Problem
After creating task with old date and clicking "Today", header disappears

### Root Cause
Header is drawn with fixed width `canvas_width * 10`, but when timeline extends far back (to 1970), the header doesn't cover the full range.

### Fix Required

**File**: `main.py`, `draw_timeline_header()` method

```python
def draw_timeline_header(self):
    """Draw timeline header with dates"""
    header_height = config.TIMELINE['header_height']
    slot_width = self.timeline_manager.get_slot_width()
    
    # Calculate actual timeline width based on date range
    if self.timeline_manager.view_start_date and self.timeline_manager.view_end_date:
        start = parse_date(self.timeline_manager.view_start_date)
        end = parse_date(self.timeline_manager.view_end_date)
        days = (end - start).days
        total_width = days * 2 * slot_width  # 2 slots per day
    else:
        total_width = self.canvas.winfo_width() * 10
    
    # Background - use calculated width
    self.canvas.create_rectangle(
        0, 0, total_width, header_height,
        fill='#F5F5F5', outline='#E0E0E0',
        tags='header_bg'
    )
    
    # Draw date labels for entire range
    visible_dates = self.timeline_manager.get_visible_dates(total_width)
    
    # ... rest of code
```

---

## 📊 Current Status Summary

### ✅ Working Features
1. Jump to Today (mostly - header issue)
2. Multi-Phase Editor
3. Mouse/Trackpad Scrolling
4. Adaptive Text Rendering
5. Extended Historical View (1970+)
6. Continuous Zoom Slider (5-400%)

### ❌ Broken Features
1. Click-to-Edit (not working at all)
2. Timeline Header (disappears with old dates)
3. Sticky Header/Task Names (not implemented)

### 🔧 Priority Order
1. **CRITICAL**: Fix sticky header and task names (Issue #1)
2. **HIGH**: Fix timeline header disappearing (Issue #3)
3. **HIGH**: Debug and fix click-to-edit (Issue #2)

---

## 🚀 Recommended Next Steps

### Immediate (This Session if Tokens Allow)
1. Add debug logging to click handler
2. Fix timeline header width calculation
3. Document exact steps to reproduce issues

### Next Session
1. Implement sticky header/task names (2-3 hours)
2. Fix click-to-edit based on debug output
3. Comprehensive testing

### Testing Checklist
- [ ] Create task with date in 1970s
- [ ] Click "Today" button
- [ ] Verify header still visible
- [ ] Scroll horizontally - header should stay
- [ ] Scroll vertically - task names should stay
- [ ] Click on task name - should open dialog
- [ ] Click on phase bar - should open dialog
- [ ] Zoom to 5% - critical dates visible
- [ ] Zoom to 400% - everything readable

---

**Last Updated**: 2026-01-17 07:20 PST
**Token Budget**: Approaching limit
**Status**: Needs continuation in new session
