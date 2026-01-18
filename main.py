#!/usr/bin/env python3
"""
Task Timeline Planner - Main Application
A modern task timeline calendar/planner with multi-phase support
"""

import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import config
from models import Task, Phase, Checkpoint, Reminder
from managers import DataManager, TaskManager, TimelineManager
from utils.date_utils import get_today, format_date, parse_date
from utils.keyboard_shortcuts import KeyboardShortcutHandler
from utils.color_utils import get_color_by_priority_urgency


class TaskTimelinePlanner(tk.Tk):
    """Main application window"""
    
    def __init__(self, file_to_open=None):
        super().__init__()
        
        # Initialize managers
        self.data_manager = DataManager(self)
        self.task_manager = TaskManager()
        self.timeline_manager = TimelineManager()
        self.keyboard_handler = KeyboardShortcutHandler(self)
        
        # Tooltip management
        self.tooltip_window = None
        self.tooltip_id = None
        
        # Setup window
        self.title(f"{config.APP_NAME} - Untitled")
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(config.MIN_WINDOW_WIDTH, config.MIN_WINDOW_HEIGHT)
        
        # Create UI
        self.create_menu()
        self.create_toolbar()
        self.create_main_layout()
        self.create_status_bar()
        
        # Setup keyboard shortcuts
        self.keyboard_handler.setup_shortcuts()
        
        # Setup auto-save
        self.data_manager.setup_auto_save()
        
        # Load file if provided, otherwise load sample data
        if file_to_open and Path(file_to_open).exists():
            self.after(100, lambda: self.load_file_on_startup(file_to_open))
        else:
            self.load_sample_data()
        
        # Center on today after loading
        self.after(200, self.jump_to_today)
    
    def load_file_on_startup(self, filepath):
        """Load a file on application startup"""
        data = self.data_manager.load_from_file(filepath)
        if data:
            # Load tasks
            self.task_manager.clear_tasks()
            tasks = self.data_manager.parse_tasks_from_data(data)
            for task in tasks:
                self.task_manager.add_task(task, add_to_undo=False)
                
            # Load timeline settings
            settings = data.get('timeline_settings', {})
            self.timeline_manager.zoom_level = settings.get('zoom_level', 1.0)
            
            self.update_title()
            self.draw_timeline()
            self.status_bar.config(text=f"Opened: {filepath}")
        else:
            messagebox.showerror("Error", f"Failed to open file: {filepath}")
            self.load_sample_data()
        
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Project", command=self.new_project)
        file_menu.add_command(label="Open...", command=self.open_file, accelerator="Cmd+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Cmd+S")
        file_menu.add_command(label="Save As...", command=self.save_file_as, accelerator="Cmd+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Quit", command=self.quit_app, accelerator="Cmd+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Cmd+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Cmd+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="New Task", command=self.new_task, accelerator="Cmd+N")
        edit_menu.add_command(label="Delete Task", command=self.delete_selected_task, accelerator="Delete")
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Zoom In", command=self.zoom_in, accelerator="Cmd++")
        view_menu.add_command(label="Zoom Out", command=self.zoom_out, accelerator="Cmd+-")
        view_menu.add_command(label="Reset Zoom", command=self.zoom_reset, accelerator="Cmd+0")
        view_menu.add_separator()
        view_menu.add_command(label="Jump to Today", command=self.jump_to_today, accelerator="Cmd+T")
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        
    def create_toolbar(self):
        """Create toolbar"""
        toolbar = ttk.Frame(self, relief=tk.RAISED, borderwidth=1)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # New Task button
        ttk.Button(toolbar, text="➕ New Task", command=self.new_task).pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Zoom controls with slider
        ttk.Label(toolbar, text="Zoom:").pack(side=tk.LEFT, padx=(5, 2))
        
        # Zoom slider (5% to 400%)
        self.zoom_var = tk.DoubleVar(value=self.timeline_manager.zoom_level * 100)
        self.zoom_slider = ttk.Scale(
            toolbar,
            from_=5,
            to=400,
            orient=tk.HORIZONTAL,
            variable=self.zoom_var,
            command=self.on_zoom_change,
            length=150
        )
        self.zoom_slider.pack(side=tk.LEFT, padx=2)
        
        # Zoom level label
        self.zoom_label = ttk.Label(toolbar, text=f"{int(self.timeline_manager.zoom_level * 100)}%")
        self.zoom_label.pack(side=tk.LEFT, padx=2)
        
        # Reset zoom button
        ttk.Button(toolbar, text="Reset", command=self.zoom_reset, width=6).pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Today button
        ttk.Button(toolbar, text="📅 Today", command=self.jump_to_today).pack(side=tk.LEFT, padx=2)
        
        # Search
        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(10, 2))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.on_search_change())
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=2)
        
    def create_main_layout(self):
        """Create main layout with Excel-style frozen headers"""
        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Single canvas with scrollbars
        self.h_scrollbar = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL)
        self.v_scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL)
        
        self.canvas = tk.Canvas(main_frame, bg='white',
                               xscrollcommand=self.on_h_scroll,
                               yscrollcommand=self.on_v_scroll,
                               highlightthickness=0)
        
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure scrollbars
        self.h_scrollbar.config(command=self.canvas.xview)
        self.v_scrollbar.config(command=self.canvas.yview)
        
        # Bind canvas events
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        self.canvas.bind('<Motion>', self.on_canvas_motion)
        
        # Mouse wheel bindings for scrolling - platform specific
        self.canvas.bind_all('<MouseWheel>', self.on_mouse_wheel)
        self.canvas.bind_all('<Shift-MouseWheel>', self.on_shift_mouse_wheel)
        self.canvas.bind_all('<Button-4>', self.on_mouse_wheel_linux)
        self.canvas.bind_all('<Button-5>', self.on_mouse_wheel_linux)
        
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ttk.Label(
            self,
            text="Ready",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_h_scroll(self, *args):
        """Handle horizontal scroll and update scrollbar"""
        self.h_scrollbar.set(*args)
        self.redraw_frozen_headers()
    
    def on_v_scroll(self, *args):
        """Handle vertical scroll and update scrollbar"""
        self.v_scrollbar.set(*args)
        self.redraw_frozen_headers()
    
    def redraw_frozen_headers(self):
        """Redraw frozen headers at current scroll position"""
        # Delete existing frozen headers
        self.canvas.delete('frozen_header')
        self.canvas.delete('frozen_task_name')
        
        # Get current scroll position
        x_view = self.canvas.xview()
        y_view = self.canvas.yview()
        
        # Get scroll region
        scroll_region = self.canvas.cget('scrollregion')
        if not scroll_region:
            return
        
        x1, y1, x2, y2 = map(float, scroll_region.split())
        total_width = x2 - x1
        total_height = y2 - y1
        
        # Calculate visible area in canvas coordinates
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        visible_x_start = x1 + (x_view[0] * total_width)
        visible_x_end = x1 + (x_view[1] * total_width)
        visible_y_start = y1 + (y_view[0] * total_height)
        visible_y_end = y1 + (y_view[1] * total_height)
        
        # Draw frozen date header at top
        self.draw_frozen_date_header(visible_x_start, visible_x_end, visible_y_start)
        
        # Draw frozen task names on left
        self.draw_frozen_task_names(visible_x_start, visible_y_start, visible_y_end)
    
    def draw_frozen_date_header(self, visible_x_start, visible_x_end, visible_y_start):
        """Draw date header that stays at top of viewport"""
        header_height = 80
        slot_width = self.timeline_manager.get_slot_width()
        
        # Background for header
        self.canvas.create_rectangle(
            visible_x_start, visible_y_start,
            visible_x_end, visible_y_start + header_height,
            fill='#F5F5F5', outline='#E0E0E0',
            tags='frozen_header'
        )
        
        # Calculate which dates are visible
        if not self.timeline_manager.view_start_date:
            return
        
        start_date = parse_date(self.timeline_manager.view_start_date)
        
        # Calculate start slot index
        start_slot = int(visible_x_start / slot_width)
        end_slot = int(visible_x_end / slot_width) + 1
        
        # Draw visible date labels
        for slot_idx in range(start_slot, end_slot):
            x = slot_idx * slot_width
            
            # Calculate date for this slot
            days_offset = slot_idx // 2
            time_str = "AM" if slot_idx % 2 == 0 else "PM"
            current_date = start_date + timedelta(days=days_offset)
            date_str = current_date.strftime('%Y-%m-%d')
            
            # Grid line
            self.canvas.create_line(
                x, visible_y_start,
                x, visible_y_start + header_height,
                fill='#E0E0E0', width=1,
                tags='frozen_header'
            )
            
            # Date label (only for AM slots)
            if time_str == "AM":
                is_critical_date = (current_date.day == 1) or (slot_idx % 14 == 0)
                
                if self.timeline_manager.zoom_level > 0.5:
                    date_display = format_date(current_date, 'display')
                    self.canvas.create_text(
                        x + slot_width, visible_y_start + 20,
                        text=date_display,
                        font=('SF Pro', 10, 'bold'),
                        fill='#333333',
                        tags='frozen_header'
                    )
                elif self.timeline_manager.zoom_level > 0.25:
                    date_display = current_date.strftime('%m/%d')
                    self.canvas.create_text(
                        x + slot_width, visible_y_start + 20,
                        text=date_display,
                        font=('SF Pro', 9),
                        fill='#333333',
                        tags='frozen_header'
                    )
                elif is_critical_date:
                    date_display = current_date.strftime('%m/%d')
                    self.canvas.create_text(
                        x + slot_width, visible_y_start + 20,
                        text=date_display,
                        font=('SF Pro', 8),
                        fill='#666666',
                        tags='frozen_header'
                    )
            
            # Time label
            if self.timeline_manager.zoom_level > 0.25:
                self.canvas.create_text(
                    x + slot_width // 2, visible_y_start + header_height - 15,
                    text=time_str,
                    font=('SF Pro', 9),
                    fill='#666666',
                    tags='frozen_header'
                )
    
    def draw_frozen_task_names(self, visible_x_start, visible_y_start, visible_y_end):
        """Draw task names that stay on left of viewport"""
        task_name_width = 200
        row_height = config.TIMELINE['row_height']
        
        # Background for task names column
        self.canvas.create_rectangle(
            visible_x_start, visible_y_start + 80,
            visible_x_start + task_name_width, visible_y_end,
            fill='white', outline='#E0E0E0',
            tags='frozen_task_name'
        )
        
        # Draw task names that are visible
        for task in self.task_manager.get_tasks_sorted():
            row_y = self.timeline_manager.get_row_y(task.row_position)
            
            # Check if this task row is visible
            if row_y + row_height < visible_y_start + 80 or row_y > visible_y_end:
                continue
            
            text_y = row_y + row_height // 2
            
            # Create task name text
            text_id = self.canvas.create_text(
                visible_x_start + 100, text_y,
                text=task.name,
                font=('SF Pro', 11, 'bold'),
                fill='#333333',
                anchor=tk.CENTER,
                tags='frozen_task_name'
            )
            
            # Add background
            bbox = self.canvas.bbox(text_id)
            if bbox:
                self.canvas.create_rectangle(
                    bbox[0] - 4, bbox[1] - 2,
                    bbox[2] + 4, bbox[3] + 2,
                    fill='white',
                    outline='#E0E0E0',
                    tags='frozen_task_name'
                )
                self.canvas.tag_raise(text_id)
        
        # Draw corner cell (top-left)
        self.canvas.create_rectangle(
            visible_x_start, visible_y_start,
            visible_x_start + task_name_width, visible_y_start + 80,
            fill='#F5F5F5', outline='#E0E0E0',
            tags='frozen_task_name'
        )
        self.canvas.create_text(
            visible_x_start + 100, visible_y_start + 40,
            text="Tasks",
            font=('SF Pro', 12, 'bold'),
            fill='#333333',
            tags='frozen_task_name'
        )
        
    
    def draw_timeline(self):
        """Draw the timeline on canvas"""
        # Clear canvas (but not frozen headers)
        for tag in self.canvas.find_all():
            tags = self.canvas.gettags(tag)
            if 'frozen_header' not in tags and 'frozen_task_name' not in tags:
                self.canvas.delete(tag)
        
        if not self.task_manager.tasks:
            # Show empty state
            self.canvas.create_text(
                self.canvas.winfo_width() // 2,
                self.canvas.winfo_height() // 2,
                text="No tasks yet. Click '➕ New Task' to get started!",
                font=('SF Pro', 14),
                fill='#999999'
            )
            return
            
        # Update timeline range
        start_date, end_date = self.timeline_manager.get_timeline_range(self.task_manager.tasks)
        self.timeline_manager.view_start_date = start_date
        self.timeline_manager.view_end_date = end_date
        
        # Draw timeline header (background layer)
        self.draw_timeline_header()
        
        # Draw today marker
        self.draw_today_marker()
        
        # Draw tasks
        for task in self.task_manager.get_tasks_sorted():
            self.draw_task(task)
            
        # Update scroll region
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
        
        # Draw frozen headers on top
        self.redraw_frozen_headers()
    
    def draw_task(self, task: Task):
        """Draw task name and phases"""
        row_y = self.timeline_manager.get_row_y(task.row_position)
        row_height = config.TIMELINE['row_height']
        bar_height = config.TIMELINE['task_bar_height']
        
        # Draw task name on the left
        text_y = row_y + row_height // 2
        text_id = self.canvas.create_text(
            100, text_y,
            text=task.name,
            font=('SF Pro', 11, 'bold'),
            fill='#333333',
            anchor=tk.CENTER,
            tags=f'task_{task.task_id}'
        )
        
        # Add background for task name
        bbox = self.canvas.bbox(text_id)
        if bbox:
            self.canvas.create_rectangle(
                bbox[0] - 4, bbox[1] - 2,
                bbox[2] + 4, bbox[3] + 2,
                fill='white',
                outline='#E0E0E0',
                tags=f'task_bg_{task.task_id}'
            )
            self.canvas.tag_raise(text_id)
        
        # Draw phases
        for phase in task.phases:
            self.draw_phase(phase, row_y, bar_height)
        
    def draw_timeline_header(self):
        """Draw timeline header with dates"""
        header_height = 80
        slot_width = self.timeline_manager.get_slot_width()
        
        # Calculate actual timeline width based on date range
        if self.timeline_manager.view_start_date and self.timeline_manager.view_end_date:
            start = parse_date(self.timeline_manager.view_start_date)
            end = parse_date(self.timeline_manager.view_end_date)
            days = (end - start).days + 1
            total_width = days * 2 * slot_width
        else:
            total_width = 10000
        
        # Background
        self.canvas.create_rectangle(
            0, 0, total_width, header_height,
            fill='#F5F5F5', outline='#E0E0E0',
            tags='header_bg'
        )
        
        # Draw date labels for entire range
        visible_dates = self.timeline_manager.get_visible_dates(total_width)
        
        for i, (date_str, time_str) in enumerate(visible_dates):
            x = i * slot_width
            
            # Weekend highlighting
            if time_str == "AM" and self.timeline_manager.is_date_weekend(date_str):
                self.canvas.create_rectangle(
                    x, header_height,
                    x + slot_width * 2, 10000,
                    fill='#F9F9F9', outline='', tags='weekend'
                )
            
            # Grid lines
            self.canvas.create_line(
                x, 0, x, 10000,
                fill='#E0E0E0', width=1
            )
            
            # Date label
            if time_str == "AM":
                date = parse_date(date_str)
                is_critical_date = (date.day == 1) or (i % 14 == 0)
                
                if self.timeline_manager.zoom_level > 0.5:
                    date_display = format_date(date, 'display')
                    self.canvas.create_text(
                        x + slot_width, 20,
                        text=date_display,
                        font=('SF Pro', 10, 'bold'),
                        fill='#333333',
                        tags='header'
                    )
                elif self.timeline_manager.zoom_level > 0.25:
                    date_display = date.strftime('%m/%d')
                    self.canvas.create_text(
                        x + slot_width, 20,
                        text=date_display,
                        font=('SF Pro', 9),
                        fill='#333333',
                        tags='header'
                    )
                elif is_critical_date:
                    date_display = date.strftime('%m/%d')
                    self.canvas.create_text(
                        x + slot_width, 20,
                        text=date_display,
                        font=('SF Pro', 8),
                        fill='#666666',
                        tags='header'
                    )
            
            # Time label
            if self.timeline_manager.zoom_level > 0.25:
                self.canvas.create_text(
                    x + slot_width // 2, header_height - 15,
                    text=time_str,
                    font=('SF Pro', 9),
                    fill='#666666',
                    tags='header'
                )
            
    def draw_today_marker(self):
        """Draw today marker line"""
        today_x = self.timeline_manager.get_today_x()
        header_height = 80
        self.canvas.create_line(
            today_x, header_height, today_x, 10000,
            fill=config.COLORS['today_marker'],
            width=2,
            tags='today_marker'
        )
        
            
    def draw_phase(self, phase: Phase, row_y: int, bar_height: int):
        """Draw a phase bar"""
        # Calculate positions
        x1 = self.timeline_manager.date_to_x(phase.start_date, phase.start_time)
        x2 = self.timeline_manager.date_to_x(phase.end_date, phase.end_time)
        y1 = row_y + (config.TIMELINE['row_height'] - bar_height) // 2
        y2 = y1 + bar_height
        
        # Draw phase bar
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=phase.color,
            outline='#CCCCCC',
            width=1,
            tags=f'phase_{phase.phase_id}'
        )
        
        # Draw progress overlay
        if phase.progress > 0:
            progress_width = (x2 - x1) * (phase.progress / 100)
            self.canvas.create_rectangle(
                x1, y1, x1 + progress_width, y2,
                fill=phase.color,
                outline='',
                stipple='gray50',
                tags=f'progress_{phase.phase_id}'
            )
        
        # Draw phase name - adaptive based on zoom and bar width
        bar_width = x2 - x1
        if self.timeline_manager.zoom_level > 0.5 and bar_width > 80:
            # Full text at normal zoom with sufficient width
            self.canvas.create_text(
                (x1 + x2) // 2, (y1 + y2) // 2,
                text=f"{phase.phase_name} ({phase.progress}%)",
                font=('SF Pro', 9),
                fill='white',
                tags=f'phase_text_{phase.phase_id}'
            )
        elif self.timeline_manager.zoom_level > 0.25 and bar_width > 40:
            # Abbreviated text at medium zoom
            self.canvas.create_text(
                (x1 + x2) // 2, (y1 + y2) // 2,
                text=f"{phase.progress}%",
                font=('SF Pro', 8),
                fill='white',
                tags=f'phase_text_{phase.phase_id}'
            )
        # Hide text when zoom <= 0.25 or bar too narrow
        
        # Draw checkpoints as vertical lines
        for cp in phase.checkpoints:
            cp_x = self.timeline_manager.date_to_x(cp.date, cp.time)
            marker_color = '#7ED321' if cp.completed else '#F5A623'
            # Draw vertical line from top of phase bar to bottom
            line_id = self.canvas.create_line(
                cp_x, y1, cp_x, y2,
                fill=marker_color,
                width=3,
                tags=(f'checkpoint_{cp.checkpoint_id}', 'checkpoint')
            )
            # Store checkpoint object reference for tooltip and editing
            self.canvas.tag_bind(f'checkpoint_{cp.checkpoint_id}', '<Enter>',
                                lambda e, checkpoint=cp: self.show_checkpoint_tooltip(e, checkpoint))
            self.canvas.tag_bind(f'checkpoint_{cp.checkpoint_id}', '<Leave>',
                                lambda e: self.hide_tooltip())
            self.canvas.tag_bind(f'checkpoint_{cp.checkpoint_id}', '<Button-1>',
                                lambda e, checkpoint=cp, p=phase: self.edit_checkpoint(checkpoint, p))
        
        # Draw reminders as vertical lines
        for rem in phase.reminders:
            rem_x = self.timeline_manager.date_to_x(rem.date, rem.time)
            marker_color = '#9E9E9E' if rem.triggered else '#2196F3'
            # Draw vertical line from top of phase bar to bottom
            line_id = self.canvas.create_line(
                rem_x, y1, rem_x, y2,
                fill=marker_color,
                width=3,
                dash=(4, 2),  # Dashed line for reminders
                tags=(f'reminder_{rem.reminder_id}', 'reminder')
            )
            # Store reminder object reference for tooltip and editing
            self.canvas.tag_bind(f'reminder_{rem.reminder_id}', '<Enter>',
                                lambda e, reminder=rem: self.show_reminder_tooltip(e, reminder))
            self.canvas.tag_bind(f'reminder_{rem.reminder_id}', '<Leave>',
                                lambda e: self.hide_tooltip())
            self.canvas.tag_bind(f'reminder_{rem.reminder_id}', '<Button-1>',
                                lambda e, reminder=rem, p=phase: self.edit_reminder(reminder, p))
            
    def on_canvas_configure(self, event):
        """Handle canvas resize"""
        self.draw_timeline()
    
    def on_canvas_motion(self, event):
        """Handle mouse motion for hover effects"""
        # Convert to canvas coordinates
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Check if hovering over checkpoint or reminder
        items = self.canvas.find_overlapping(canvas_x - 2, canvas_y - 2, canvas_x + 2, canvas_y + 2)
        
        hovering_checkpoint_or_reminder = False
        for item in items:
            tags = self.canvas.gettags(item)
            if 'checkpoint' in tags or 'reminder' in tags:
                hovering_checkpoint_or_reminder = True
                break
        
        # Hide tooltip if not hovering over checkpoint/reminder
        if not hovering_checkpoint_or_reminder:
            self.hide_tooltip()
    
    def show_checkpoint_tooltip(self, event, checkpoint):
        """Show tooltip for checkpoint"""
        self.hide_tooltip()  # Hide any existing tooltip
        
        # Create tooltip window
        self.tooltip_window = tk.Toplevel(self)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_attributes('-topmost', True)
        
        # Position tooltip near cursor
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Create tooltip content
        frame = tk.Frame(self.tooltip_window, bg='#FFFACD', relief=tk.SOLID, borderwidth=1)
        frame.pack()
        
        # Status icon
        status_icon = "✓" if checkpoint.completed else "○"
        status_text = "Completed" if checkpoint.completed else "Pending"
        
        # Title
        title_label = tk.Label(frame, text=f"{status_icon} Checkpoint",
                              font=('SF Pro', 10, 'bold'), bg='#FFFACD', fg='#333333')
        title_label.pack(anchor=tk.W, padx=8, pady=(6, 2))
        
        # Name
        name_label = tk.Label(frame, text=checkpoint.name,
                             font=('SF Pro', 11, 'bold'), bg='#FFFACD', fg='#000000')
        name_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Date and time
        date_label = tk.Label(frame, text=f"📅 {checkpoint.date} {checkpoint.time}",
                             font=('SF Pro', 9), bg='#FFFACD', fg='#666666')
        date_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Status
        status_label = tk.Label(frame, text=f"Status: {status_text}",
                               font=('SF Pro', 9), bg='#FFFACD', fg='#666666')
        status_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Notes (if any)
        if checkpoint.notes:
            notes_label = tk.Label(frame, text=f"Notes: {checkpoint.notes}",
                                  font=('SF Pro', 9), bg='#FFFACD', fg='#666666',
                                  wraplength=250, justify=tk.LEFT)
            notes_label.pack(anchor=tk.W, padx=8, pady=(2, 6))
        else:
            # Add bottom padding
            tk.Label(frame, text="", bg='#FFFACD').pack(pady=2)
    
    def show_reminder_tooltip(self, event, reminder):
        """Show tooltip for reminder"""
        self.hide_tooltip()  # Hide any existing tooltip
        
        # Create tooltip window
        self.tooltip_window = tk.Toplevel(self)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_attributes('-topmost', True)
        
        # Position tooltip near cursor
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Create tooltip content
        frame = tk.Frame(self.tooltip_window, bg='#E3F2FD', relief=tk.SOLID, borderwidth=1)
        frame.pack()
        
        # Status icon
        status_icon = "✓" if reminder.triggered else "🔔"
        status_text = "Triggered" if reminder.triggered else "Active"
        
        # Title
        title_label = tk.Label(frame, text=f"{status_icon} Reminder",
                              font=('SF Pro', 10, 'bold'), bg='#E3F2FD', fg='#333333')
        title_label.pack(anchor=tk.W, padx=8, pady=(6, 2))
        
        # Name
        name_label = tk.Label(frame, text=reminder.name,
                             font=('SF Pro', 11, 'bold'), bg='#E3F2FD', fg='#000000')
        name_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Date and time
        date_label = tk.Label(frame, text=f"📅 {reminder.date} {reminder.time}",
                             font=('SF Pro', 9), bg='#E3F2FD', fg='#666666')
        date_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Status
        status_label = tk.Label(frame, text=f"Status: {status_text}",
                               font=('SF Pro', 9), bg='#E3F2FD', fg='#666666')
        status_label.pack(anchor=tk.W, padx=8, pady=2)
        
        # Notes (if any)
        if reminder.notes:
            notes_label = tk.Label(frame, text=f"Notes: {reminder.notes}",
                                  font=('SF Pro', 9), bg='#E3F2FD', fg='#666666',
                                  wraplength=250, justify=tk.LEFT)
            notes_label.pack(anchor=tk.W, padx=8, pady=(2, 6))
        else:
            # Add bottom padding
            tk.Label(frame, text="", bg='#E3F2FD').pack(pady=2)
    
    def hide_tooltip(self):
        """Hide tooltip window"""
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None
        if self.tooltip_id:
            self.after_cancel(self.tooltip_id)
            self.tooltip_id = None
    
    def center_window(self, window):
        """Center a window relative to the main application window"""
        window.update_idletasks()
        
        # Get main window position and size
        main_x = self.winfo_x()
        main_y = self.winfo_y()
        main_width = self.winfo_width()
        main_height = self.winfo_height()
        
        # Get dialog window size
        dialog_width = window.winfo_width()
        dialog_height = window.winfo_height()
        
        # Calculate center position
        x = main_x + (main_width - dialog_width) // 2
        y = main_y + (main_height - dialog_height) // 2
        
        # Ensure window is not off-screen
        x = max(0, x)
        y = max(0, y)
        
        window.geometry(f"+{x}+{y}")
    
    def edit_checkpoint(self, checkpoint, phase):
        """Edit checkpoint dialog"""
        self.hide_tooltip()  # Hide tooltip when opening edit dialog
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Checkpoint")
        dialog.geometry("500x350")
        dialog.transient(self)
        self.center_window(dialog)
        dialog.grab_set()
        
        # Name
        ttk.Label(dialog, text="Checkpoint Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_var = tk.StringVar(value=checkpoint.name)
        ttk.Entry(dialog, textvariable=name_var, width=40).grid(row=0, column=1, columnspan=2, padx=10, pady=10, sticky=tk.W)
        
        # Date
        ttk.Label(dialog, text="Date (YYYY-MM-DD):").grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        date_var = tk.StringVar(value=checkpoint.date)
        ttk.Entry(dialog, textvariable=date_var, width=20).grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Time
        ttk.Label(dialog, text="Time:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        time_var = tk.StringVar(value=checkpoint.time)
        ttk.Combobox(dialog, textvariable=time_var, values=["AM", "PM"], width=10).grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Status
        ttk.Label(dialog, text="Status:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        completed_var = tk.BooleanVar(value=checkpoint.completed)
        ttk.Checkbutton(dialog, text="Completed", variable=completed_var).grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Notes
        ttk.Label(dialog, text="Notes:").grid(row=4, column=0, sticky=tk.NW, padx=10, pady=10)
        notes_text = tk.Text(dialog, width=40, height=5)
        notes_text.grid(row=4, column=1, columnspan=2, padx=10, pady=10, sticky=tk.W)
        notes_text.insert('1.0', checkpoint.notes)
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        def save_checkpoint():
            checkpoint.name = name_var.get().strip()
            checkpoint.date = date_var.get().strip()
            checkpoint.time = time_var.get()
            checkpoint.completed = completed_var.get()
            checkpoint.notes = notes_text.get('1.0', 'end-1c').strip()
            
            if checkpoint.completed and not checkpoint.completed_date:
                checkpoint.mark_completed()
            elif not checkpoint.completed:
                checkpoint.mark_incomplete()
            
            self.data_manager.mark_unsaved_changes()
            self.draw_timeline()
            dialog.destroy()
        
        def delete_checkpoint():
            response = messagebox.askyesno(
                "Delete Checkpoint",
                f"Are you sure you want to delete checkpoint '{checkpoint.name}'?"
            )
            if response:
                phase.checkpoints.remove(checkpoint)
                self.data_manager.mark_unsaved_changes()
                self.draw_timeline()
                dialog.destroy()
        
        ttk.Button(button_frame, text="Save", command=save_checkpoint).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=delete_checkpoint).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def edit_reminder(self, reminder, phase):
        """Edit reminder dialog"""
        self.hide_tooltip()  # Hide tooltip when opening edit dialog
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Reminder")
        dialog.geometry("500x350")
        dialog.transient(self)
        self.center_window(dialog)
        dialog.grab_set()
        
        # Name
        ttk.Label(dialog, text="Reminder Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_var = tk.StringVar(value=reminder.name)
        ttk.Entry(dialog, textvariable=name_var, width=40).grid(row=0, column=1, columnspan=2, padx=10, pady=10, sticky=tk.W)
        
        # Date
        ttk.Label(dialog, text="Date (YYYY-MM-DD):").grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        date_var = tk.StringVar(value=reminder.date)
        ttk.Entry(dialog, textvariable=date_var, width=20).grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Time
        ttk.Label(dialog, text="Time:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        time_var = tk.StringVar(value=reminder.time)
        ttk.Combobox(dialog, textvariable=time_var, values=["AM", "PM"], width=10).grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Status
        ttk.Label(dialog, text="Status:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        triggered_var = tk.BooleanVar(value=reminder.triggered)
        ttk.Checkbutton(dialog, text="Triggered", variable=triggered_var).grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Notes
        ttk.Label(dialog, text="Notes:").grid(row=4, column=0, sticky=tk.NW, padx=10, pady=10)
        notes_text = tk.Text(dialog, width=40, height=5)
        notes_text.grid(row=4, column=1, columnspan=2, padx=10, pady=10, sticky=tk.W)
        notes_text.insert('1.0', reminder.notes)
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        def save_reminder():
            reminder.name = name_var.get().strip()
            reminder.date = date_var.get().strip()
            reminder.time = time_var.get()
            reminder.triggered = triggered_var.get()
            reminder.notes = notes_text.get('1.0', 'end-1c').strip()
            
            if reminder.triggered and not reminder.triggered_date:
                reminder.trigger()
            elif not reminder.triggered:
                reminder.reset()
            
            self.data_manager.mark_unsaved_changes()
            self.draw_timeline()
            dialog.destroy()
        
        def delete_reminder():
            response = messagebox.askyesno(
                "Delete Reminder",
                f"Are you sure you want to delete reminder '{reminder.name}'?"
            )
            if response:
                phase.reminders.remove(reminder)
                self.data_manager.mark_unsaved_changes()
                self.draw_timeline()
                dialog.destroy()
        
        ttk.Button(button_frame, text="Save", command=save_reminder).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=delete_reminder).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def on_canvas_click(self, event):
        """Handle canvas click"""
        # Convert canvas coordinates to account for scrolling
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Skip if clicking on header area
        if canvas_y < 80:
            return
        
        # Get clicked items - try larger area for better hit detection
        items = self.canvas.find_overlapping(
            canvas_x - 2, canvas_y - 2,
            canvas_x + 2, canvas_y + 2
        )
        
        if items:
            # First pass: Check for checkpoints and reminders (highest priority)
            for item in items:
                tags = self.canvas.gettags(item)
                
                for tag in tags:
                    # Check for checkpoint click (highest priority)
                    if tag.startswith('checkpoint_'):
                        # Checkpoint clicks are handled by tag bindings
                        return
                    # Check for reminder click (highest priority)
                    elif tag.startswith('reminder_'):
                        # Reminder clicks are handled by tag bindings
                        return
            
            # Second pass: Check for task names and phases
            for item in items:
                tags = self.canvas.gettags(item)
                
                for tag in tags:
                    # Check for task name click
                    if tag.startswith('task_'):
                        task_id = tag.replace('task_', '', 1)
                        task = self.task_manager.get_task_by_id(task_id)
                        if task:
                            self.task_manager.selected_task = task
                            self.show_task_dialog(task)
                            return
                    # Check for phase click
                    elif tag.startswith('phase_') and not tag.startswith('phase_text_'):
                        phase_id = tag.replace('phase_', '', 1)
                        # Find task containing this phase
                        for task in self.task_manager.tasks:
                            for phase in task.phases:
                                if phase.phase_id == phase_id:
                                    self.task_manager.selected_task = task
                                    self.show_task_dialog(task)
                                    return
                        
            
    def on_search_change(self):
        """Handle search input change"""
        query = self.search_var.get()
        # For now, just redraw (in full implementation, would filter)
        self.draw_timeline()
        self.status_bar.config(text=f"Search: {query}" if query else "Ready")
        
    def on_mouse_wheel(self, event):
        """Handle vertical mouse wheel scrolling (macOS)"""
        if hasattr(event, 'delta'):
            # macOS trackpad/mouse
            delta = event.delta
            # Normalize delta for smooth scrolling
            if abs(delta) < 5:
                # Trackpad - use delta directly
                self.canvas.yview_scroll(-delta, "units")
            else:
                # Mouse wheel - scale down
                self.canvas.yview_scroll(int(-delta/120), "units")
    
    def on_mouse_wheel_linux(self, event):
        """Handle mouse wheel scrolling (Linux)"""
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
    
    def on_shift_mouse_wheel(self, event):
        """Handle horizontal mouse wheel scrolling (with Shift)"""
        if hasattr(event, 'delta'):
            delta = event.delta
            if abs(delta) < 5:
                self.canvas.xview_scroll(-delta, "units")
            else:
                self.canvas.xview_scroll(int(-delta/120), "units")
        
    # File operations
    def new_project(self):
        """Create new project"""
        if self.data_manager.has_unsaved_changes:
            response = messagebox.askyesnocancel(
                "Unsaved Changes",
                "Do you want to save changes before creating a new project?"
            )
            if response is None:  # Cancel
                return
            elif response:  # Yes
                self.save_file()
                
        self.task_manager.clear_tasks()
        self.data_manager.current_file = None
        self.update_title()
        self.draw_timeline()
        
    def open_file(self):
        """Open project file"""
        filepath = filedialog.askopenfilename(
            title="Open Project",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            data = self.data_manager.load_from_file(filepath)
            if data:
                # Load tasks
                self.task_manager.clear_tasks()
                tasks = self.data_manager.parse_tasks_from_data(data)
                for task in tasks:
                    self.task_manager.add_task(task, add_to_undo=False)
                    
                # Load timeline settings
                settings = data.get('timeline_settings', {})
                self.timeline_manager.zoom_level = settings.get('zoom_level', 1.0)
                
                self.update_title()
                self.draw_timeline()
                self.status_bar.config(text=f"Opened: {filepath}")
            else:
                messagebox.showerror("Error", "Failed to open file")
                
    def save_file(self):
        """Save project file"""
        if not self.data_manager.current_file:
            return self.save_file_as()
            
        timeline_settings = {
            'zoom_level': self.timeline_manager.zoom_level,
            'view_start_date': self.timeline_manager.view_start_date or get_today(),
            'view_end_date': self.timeline_manager.view_end_date or get_today(),
        }
        
        success = self.data_manager.save_to_file(
            self.data_manager.current_file,
            self.task_manager.tasks,
            timeline_settings
        )
        
        if success:
            self.update_title()
            self.status_bar.config(text=f"Saved: {self.data_manager.current_file}")
        else:
            messagebox.showerror("Error", "Failed to save file")
            
        return success
        
    def save_file_as(self):
        """Save project file as"""
        filepath = filedialog.asksaveasfilename(
            title="Save Project As",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            self.data_manager.current_file = filepath
            return self.save_file()
        return False
        
    def quit_app(self):
        """Quit application"""
        if self.data_manager.has_unsaved_changes:
            response = messagebox.askyesnocancel(
                "Unsaved Changes",
                "Do you want to save changes before quitting?"
            )
            if response is None:  # Cancel
                return
            elif response:  # Yes
                if not self.save_file():
                    return
                    
        self.quit()
        
    # Task operations
    def new_task(self):
        """Create new task"""
        self.show_task_dialog(None)
        
    def show_task_dialog(self, task: Task = None):
        """Show task edit dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("Edit Task" if task else "New Task")
        dialog.geometry("800x700")
        dialog.transient(self)
        self.center_window(dialog)
        dialog.grab_set()
        
        # Task name
        ttk.Label(dialog, text="Task Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_var = tk.StringVar(value=task.name if task else "")
        ttk.Entry(dialog, textvariable=name_var, width=50).grid(row=0, column=1, columnspan=2, padx=10, pady=5, sticky=tk.W)
        
        # Description
        ttk.Label(dialog, text="Description:").grid(row=1, column=0, sticky=tk.NW, padx=10, pady=5)
        desc_text = tk.Text(dialog, width=50, height=3)
        desc_text.grid(row=1, column=1, columnspan=2, padx=10, pady=5, sticky=tk.W)
        if task:
            desc_text.insert('1.0', task.description)
            
        # Phase section
        ttk.Label(dialog, text="Phases:", font=('SF Pro', 11, 'bold')).grid(row=2, column=0, columnspan=3, sticky=tk.W, padx=10, pady=(15, 5))
        
        # Scrollable phase list
        phase_container = ttk.Frame(dialog)
        phase_container.grid(row=3, column=0, columnspan=3, padx=10, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Canvas for scrolling
        phase_canvas = tk.Canvas(phase_container, height=200, bg='white', highlightthickness=1, highlightbackground='#E0E0E0')
        phase_scrollbar = ttk.Scrollbar(phase_container, orient=tk.VERTICAL, command=phase_canvas.yview)
        phase_list_frame = ttk.Frame(phase_canvas)
        
        phase_canvas.configure(yscrollcommand=phase_scrollbar.set)
        phase_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        phase_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        canvas_frame = phase_canvas.create_window((0, 0), window=phase_list_frame, anchor=tk.NW)
        
        # Store phase data
        phase_entries = []
        
        def update_scroll_region(event=None):
            phase_canvas.configure(scrollregion=phase_canvas.bbox('all'))
            
        phase_list_frame.bind('<Configure>', update_scroll_region)
        
        def add_phase_entry(phase_data=None):
            """Add a phase entry row"""
            row_idx = len(phase_entries)
            phase_row = ttk.Frame(phase_list_frame, relief=tk.RIDGE, borderwidth=1)
            phase_row.pack(fill=tk.X, padx=5, pady=5)
            
            # Phase data storage with per-phase priority and urgency
            phase_vars = {
                'name': tk.StringVar(value=phase_data.phase_name if phase_data else f"Phase {row_idx + 1}"),
                'start_date': tk.StringVar(value=phase_data.start_date if phase_data else get_today()),
                'start_time': tk.StringVar(value=phase_data.start_time if phase_data else "AM"),
                'end_date': tk.StringVar(value=phase_data.end_date if phase_data else get_today()),
                'end_time': tk.StringVar(value=phase_data.end_time if phase_data else "PM"),
                'priority': tk.StringVar(value=phase_data.priority if phase_data else "Medium"),
                'urgency': tk.StringVar(value=phase_data.urgency if phase_data else "Medium"),
                'color': tk.StringVar(value=phase_data.color if phase_data else get_color_by_priority_urgency("Medium", "Medium")),
                'progress': tk.IntVar(value=phase_data.progress if phase_data else 0),
                'phase_obj': phase_data
            }
            
            # Phase name
            ttk.Label(phase_row, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
            ttk.Entry(phase_row, textvariable=phase_vars['name'], width=25).grid(row=0, column=1, columnspan=2, padx=5, pady=2, sticky=tk.W)
            
            # Start date/time
            ttk.Label(phase_row, text="Start:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
            ttk.Entry(phase_row, textvariable=phase_vars['start_date'], width=12).grid(row=1, column=1, padx=5, pady=2)
            ttk.Combobox(phase_row, textvariable=phase_vars['start_time'], values=["AM", "PM"], width=5).grid(row=1, column=2, padx=5, pady=2)
            
            # End date/time
            ttk.Label(phase_row, text="End:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
            ttk.Entry(phase_row, textvariable=phase_vars['end_date'], width=12).grid(row=2, column=1, padx=5, pady=2)
            ttk.Combobox(phase_row, textvariable=phase_vars['end_time'], values=["AM", "PM"], width=5).grid(row=2, column=2, padx=5, pady=2)
            
            # Priority and Urgency (per phase)
            ttk.Label(phase_row, text="Priority:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
            priority_combo = ttk.Combobox(phase_row, textvariable=phase_vars['priority'], values=config.TASK['priorities'], width=10)
            priority_combo.grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
            
            ttk.Label(phase_row, text="Urgency:").grid(row=3, column=2, sticky=tk.W, padx=5, pady=2)
            urgency_combo = ttk.Combobox(phase_row, textvariable=phase_vars['urgency'], values=config.TASK['urgencies'], width=10)
            urgency_combo.grid(row=3, column=3, sticky=tk.W, padx=5, pady=2)
            
            # Color preview and progress
            ttk.Label(phase_row, text="Color:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=2)
            color_frame = tk.Frame(phase_row, bg=phase_vars['color'].get(), width=30, height=20, relief=tk.RAISED, borderwidth=1)
            color_frame.grid(row=4, column=1, sticky=tk.W, padx=5, pady=2)
            
            # Update phase color when priority/urgency changes (ALWAYS, for all phases)
            def update_phase_color(*args):
                new_color = get_color_by_priority_urgency(phase_vars['priority'].get(), phase_vars['urgency'].get())
                phase_vars['color'].set(new_color)
                color_frame.config(bg=new_color)
            
            # Bind for ALL phases (new and existing)
            phase_vars['priority'].trace('w', update_phase_color)
            phase_vars['urgency'].trace('w', update_phase_color)
            
            ttk.Label(phase_row, text="Progress:").grid(row=4, column=2, sticky=tk.W, padx=5, pady=2)
            progress_spin = ttk.Spinbox(phase_row, from_=0, to=100, textvariable=phase_vars['progress'], width=8)
            progress_spin.grid(row=4, column=3, padx=5, pady=2)
            
            # Checkpoints and Reminders section
            events_frame = ttk.Frame(phase_row)
            events_frame.grid(row=5, column=0, columnspan=4, sticky=tk.W, padx=5, pady=5)
            
            # Store checkpoint and reminder data
            phase_vars['checkpoints'] = []
            phase_vars['reminders'] = []
            
            # Load existing checkpoints and reminders
            if phase_data:
                for cp in phase_data.checkpoints:
                    phase_vars['checkpoints'].append({
                        'name': cp.name,
                        'date': cp.date,
                        'time': cp.time,
                        'obj': cp
                    })
                for rem in phase_data.reminders:
                    phase_vars['reminders'].append({
                        'name': rem.name,
                        'date': rem.date,
                        'time': rem.time,
                        'obj': rem
                    })
            
            # Checkpoint button
            def add_checkpoint():
                cp_dialog = tk.Toplevel(dialog)
                cp_dialog.title("Add Checkpoint")
                cp_dialog.geometry("400x200")
                cp_dialog.transient(dialog)
                self.center_window(cp_dialog)
                cp_dialog.grab_set()
                
                ttk.Label(cp_dialog, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
                cp_name_var = tk.StringVar(value="Checkpoint")
                ttk.Entry(cp_dialog, textvariable=cp_name_var, width=30).grid(row=0, column=1, padx=10, pady=5)
                
                ttk.Label(cp_dialog, text="Date:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
                cp_date_var = tk.StringVar(value=get_today())
                ttk.Entry(cp_dialog, textvariable=cp_date_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
                
                ttk.Label(cp_dialog, text="Time:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
                cp_time_var = tk.StringVar(value="AM")
                ttk.Combobox(cp_dialog, textvariable=cp_time_var, values=["AM", "PM"], width=10).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
                
                def save_checkpoint():
                    phase_vars['checkpoints'].append({
                        'name': cp_name_var.get(),
                        'date': cp_date_var.get(),
                        'time': cp_time_var.get(),
                        'obj': None
                    })
                    cp_dialog.destroy()
                
                ttk.Button(cp_dialog, text="Add", command=save_checkpoint).grid(row=3, column=0, columnspan=2, pady=10)
            
            # Reminder button
            def add_reminder():
                rem_dialog = tk.Toplevel(dialog)
                rem_dialog.title("Add Reminder")
                rem_dialog.geometry("400x200")
                rem_dialog.transient(dialog)
                self.center_window(rem_dialog)
                rem_dialog.grab_set()
                
                ttk.Label(rem_dialog, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
                rem_name_var = tk.StringVar(value="Reminder")
                ttk.Entry(rem_dialog, textvariable=rem_name_var, width=30).grid(row=0, column=1, padx=10, pady=5)
                
                ttk.Label(rem_dialog, text="Date:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
                rem_date_var = tk.StringVar(value=get_today())
                ttk.Entry(rem_dialog, textvariable=rem_date_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
                
                ttk.Label(rem_dialog, text="Time:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
                rem_time_var = tk.StringVar(value="AM")
                ttk.Combobox(rem_dialog, textvariable=rem_time_var, values=["AM", "PM"], width=10).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
                
                def save_reminder():
                    phase_vars['reminders'].append({
                        'name': rem_name_var.get(),
                        'date': rem_date_var.get(),
                        'time': rem_time_var.get(),
                        'obj': None
                    })
                    rem_dialog.destroy()
                
                ttk.Button(rem_dialog, text="Add", command=save_reminder).grid(row=3, column=0, columnspan=2, pady=10)
            
            ttk.Button(events_frame, text="📍 Add Checkpoint", command=add_checkpoint, width=18).pack(side=tk.LEFT, padx=2)
            ttk.Button(events_frame, text="🔔 Add Reminder", command=add_reminder, width=18).pack(side=tk.LEFT, padx=2)
            
            # Remove button
            def remove_phase():
                phase_row.destroy()
                phase_entries.remove(phase_vars)
                update_scroll_region()
                
            ttk.Button(phase_row, text="Remove", command=remove_phase, width=8).grid(row=0, column=3, padx=5, pady=2)
            
            phase_entries.append(phase_vars)
            update_scroll_region()
            
        # Load existing phases or add default
        if task and task.phases:
            for phase in task.phases:
                add_phase_entry(phase)
        else:
            add_phase_entry()
        
        # Add Phase button
        add_phase_btn_frame = ttk.Frame(dialog)
        add_phase_btn_frame.grid(row=4, column=0, columnspan=3, pady=5)
        ttk.Button(add_phase_btn_frame, text="➕ Add Phase", command=lambda: add_phase_entry()).pack()
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        def save_task():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Task name cannot be empty")
                return
            
            if not phase_entries:
                messagebox.showerror("Error", "Task must have at least one phase")
                return
                
            if task:
                # Update existing task
                task.name = name
                task.description = desc_text.get('1.0', 'end-1c')
                
                # Clear and re-add phases
                task.phases = []
                for phase_vars in phase_entries:
                    if phase_vars['phase_obj']:
                        # Update existing phase
                        phase_vars['phase_obj'].phase_name = phase_vars['name'].get()
                        phase_vars['phase_obj'].start_date = phase_vars['start_date'].get()
                        phase_vars['phase_obj'].start_time = phase_vars['start_time'].get()
                        phase_vars['phase_obj'].end_date = phase_vars['end_date'].get()
                        phase_vars['phase_obj'].end_time = phase_vars['end_time'].get()
                        phase_vars['phase_obj'].priority = phase_vars['priority'].get()
                        phase_vars['phase_obj'].urgency = phase_vars['urgency'].get()
                        phase_vars['phase_obj'].color = phase_vars['color'].get()
                        phase_vars['phase_obj'].progress = phase_vars['progress'].get()
                        
                        # Clear and re-add checkpoints/reminders
                        phase_vars['phase_obj'].checkpoints = []
                        phase_vars['phase_obj'].reminders = []
                        
                        for cp_data in phase_vars['checkpoints']:
                            if cp_data['obj']:
                                phase_vars['phase_obj'].add_checkpoint(cp_data['obj'])
                            else:
                                phase_vars['phase_obj'].add_checkpoint(Checkpoint(
                                    name=cp_data['name'],
                                    date=cp_data['date'],
                                    time=cp_data['time']
                                ))
                        
                        for rem_data in phase_vars['reminders']:
                            if rem_data['obj']:
                                phase_vars['phase_obj'].add_reminder(rem_data['obj'])
                            else:
                                phase_vars['phase_obj'].add_reminder(Reminder(
                                    name=rem_data['name'],
                                    date=rem_data['date'],
                                    time=rem_data['time']
                                ))
                        
                        task.add_phase(phase_vars['phase_obj'])
                    else:
                        # Create new phase
                        phase = Phase(
                            phase_name=phase_vars['name'].get(),
                            start_date=phase_vars['start_date'].get(),
                            start_time=phase_vars['start_time'].get(),
                            end_date=phase_vars['end_date'].get(),
                            end_time=phase_vars['end_time'].get(),
                            priority=phase_vars['priority'].get(),
                            urgency=phase_vars['urgency'].get(),
                            color=phase_vars['color'].get(),
                            progress=phase_vars['progress'].get()
                        )
                        
                        # Add checkpoints and reminders
                        for cp_data in phase_vars['checkpoints']:
                            phase.add_checkpoint(Checkpoint(
                                name=cp_data['name'],
                                date=cp_data['date'],
                                time=cp_data['time']
                            ))
                        
                        for rem_data in phase_vars['reminders']:
                            phase.add_reminder(Reminder(
                                name=rem_data['name'],
                                date=rem_data['date'],
                                time=rem_data['time']
                            ))
                        
                        task.add_phase(phase)
            else:
                # Create new task
                new_task = Task(
                    name=name,
                    description=desc_text.get('1.0', 'end-1c'),
                    row_position=len(self.task_manager.tasks)
                )
                
                # Add phases
                for phase_vars in phase_entries:
                    phase = Phase(
                        phase_name=phase_vars['name'].get(),
                        start_date=phase_vars['start_date'].get(),
                        start_time=phase_vars['start_time'].get(),
                        end_date=phase_vars['end_date'].get(),
                        end_time=phase_vars['end_time'].get(),
                        priority=phase_vars['priority'].get(),
                        urgency=phase_vars['urgency'].get(),
                        color=phase_vars['color'].get(),
                        progress=phase_vars['progress'].get()
                    )
                    
                    # Add checkpoints and reminders
                    for cp_data in phase_vars['checkpoints']:
                        phase.add_checkpoint(Checkpoint(
                            name=cp_data['name'],
                            date=cp_data['date'],
                            time=cp_data['time']
                        ))
                    
                    for rem_data in phase_vars['reminders']:
                        phase.add_reminder(Reminder(
                            name=rem_data['name'],
                            date=rem_data['date'],
                            time=rem_data['time']
                        ))
                    
                    new_task.add_phase(phase)
                
                self.task_manager.add_task(new_task)
                
            self.data_manager.mark_unsaved_changes()
            self.draw_timeline()
            dialog.destroy()
            
        ttk.Button(button_frame, text="Save", command=save_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def delete_selected_task(self):
        """Delete selected task"""
        if self.task_manager.selected_task:
            response = messagebox.askyesno(
                "Delete Task",
                f"Are you sure you want to delete '{self.task_manager.selected_task.name}'?"
            )
            if response:
                self.task_manager.remove_task(self.task_manager.selected_task)
                self.task_manager.selected_task = None
                self.data_manager.mark_unsaved_changes()
                self.draw_timeline()
                
    # View operations
    def on_zoom_change(self, value):
        """Handle zoom slider change"""
        zoom_percent = float(value)
        self.timeline_manager.zoom_level = zoom_percent / 100.0
        self.zoom_label.config(text=f"{int(zoom_percent)}%")
        self.draw_timeline()
    
    def zoom_in(self):
        """Zoom in"""
        self.timeline_manager.zoom_in()
        self.zoom_var.set(self.timeline_manager.zoom_level * 100)
        self.zoom_label.config(text=f"{int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def zoom_out(self):
        """Zoom out"""
        self.timeline_manager.zoom_out()
        self.zoom_var.set(self.timeline_manager.zoom_level * 100)
        self.zoom_label.config(text=f"{int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def zoom_reset(self):
        """Reset zoom"""
        self.timeline_manager.reset_zoom()
        self.zoom_var.set(self.timeline_manager.zoom_level * 100)
        self.zoom_label.config(text=f"{int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def jump_to_today(self):
        """Jump to today's date"""
        today_x = self.timeline_manager.get_today_x()
        scroll_region = self.canvas.cget('scrollregion').split()
        if scroll_region:
            total_width = float(scroll_region[2])
            canvas_width = self.canvas.winfo_width()
            scroll_pos = max(0, min(1, (today_x - canvas_width / 2) / total_width))
            self.canvas.xview_moveto(scroll_pos)
            self.status_bar.config(text="Jumped to today")
        
    def focus_search(self):
        """Focus search entry"""
        self.search_entry.focus_set()
        
    # Edit operations
    def undo(self):
        """Undo last action"""
        if self.task_manager.undo():
            self.data_manager.mark_unsaved_changes()
            self.draw_timeline()
            self.status_bar.config(text="Undo")
            
    def redo(self):
        """Redo last undone action"""
        if self.task_manager.redo():
            self.data_manager.mark_unsaved_changes()
            self.draw_timeline()
            self.status_bar.config(text="Redo")
            
    # Utility methods
    def update_title(self):
        """Update window title"""
        filename = Path(self.data_manager.current_file).name if self.data_manager.current_file else "Untitled"
        unsaved = "*" if self.data_manager.has_unsaved_changes else ""
        self.title(f"{config.APP_NAME} - {filename}{unsaved}")
        
    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo(
            "About",
            f"{config.APP_NAME}\nVersion {config.APP_VERSION}\n\n"
            f"A modern task timeline calendar/planner\n"
            f"with multi-phase support and progress tracking."
        )
        
    def load_sample_data(self):
        """Load sample data for demonstration"""
        # Start with empty timeline
        pass


def main():
    """Main entry point"""
    import sys
    
    # Check if a file was passed as argument
    file_to_open = None
    if len(sys.argv) > 1:
        file_to_open = sys.argv[1]
        # Validate it's a JSON file
        if not file_to_open.endswith('.json'):
            print(f"Warning: {file_to_open} is not a JSON file")
            file_to_open = None
    
    app = TaskTimelinePlanner(file_to_open=file_to_open)
    app.mainloop()


if __name__ == "__main__":
    main()
