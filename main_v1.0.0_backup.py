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


class TaskTimelinePlanner(tk.Tk):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize managers
        self.data_manager = DataManager(self)
        self.task_manager = TaskManager()
        self.timeline_manager = TimelineManager()
        self.keyboard_handler = KeyboardShortcutHandler(self)
        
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
        
        # Load sample data for demonstration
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
        
        # Zoom controls
        ttk.Button(toolbar, text="🔍+", command=self.zoom_in, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🔍-", command=self.zoom_out, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Reset", command=self.zoom_reset, width=6).pack(side=tk.LEFT, padx=2)
        
        # Zoom level label
        self.zoom_label = ttk.Label(toolbar, text=f"Zoom: {int(self.timeline_manager.zoom_level * 100)}%")
        self.zoom_label.pack(side=tk.LEFT, padx=10)
        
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
        """Create main layout with timeline canvas"""
        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create canvas with scrollbars
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Horizontal scrollbar
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Vertical scrollbar
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Canvas
        self.canvas = tk.Canvas(
            canvas_frame,
            bg='white',
            xscrollcommand=h_scrollbar.set,
            yscrollcommand=v_scrollbar.set
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        h_scrollbar.config(command=self.canvas.xview)
        v_scrollbar.config(command=self.canvas.yview)
        
        # Bind canvas events
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        
        # Set scroll region
        self.update_scroll_region()
        
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ttk.Label(
            self, 
            text="Ready", 
            relief=tk.SUNKEN, 
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def draw_timeline(self):
        """Draw the timeline on canvas"""
        self.canvas.delete('all')
        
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
        
        # Draw header
        self.draw_timeline_header()
        
        # Draw today marker
        self.draw_today_marker()
        
        # Draw tasks
        for task in self.task_manager.get_tasks_sorted():
            self.draw_task(task)
            
        self.update_scroll_region()
        
    def draw_timeline_header(self):
        """Draw timeline header with dates"""
        header_height = config.TIMELINE['header_height']
        slot_width = self.timeline_manager.get_slot_width()
        
        # Background
        canvas_width = self.canvas.winfo_width()
        self.canvas.create_rectangle(
            0, 0, canvas_width * 10, header_height,
            fill='#F5F5F5', outline='#E0E0E0'
        )
        
        # Draw date labels
        visible_dates = self.timeline_manager.get_visible_dates(canvas_width * 10)
        
        for i, (date_str, time_str) in enumerate(visible_dates):
            x = i * slot_width
            
            # Weekend highlighting
            if time_str == "AM" and self.timeline_manager.is_date_weekend(date_str):
                self.canvas.create_rectangle(
                    x, header_height,
                    x + slot_width * 2, 10000,
                    fill='#F9F9F9', outline='', tags='weekend'
                )
            
            # Grid line
            self.canvas.create_line(
                x, 0, x, 10000,
                fill='#E0E0E0', width=1
            )
            
            # Date label (only for AM slots)
            if time_str == "AM":
                date = parse_date(date_str)
                date_display = format_date(date, 'display')
                self.canvas.create_text(
                    x + slot_width, 20,
                    text=date_display,
                    font=('SF Pro', 10, 'bold'),
                    fill='#333333'
                )
            
            # Time label
            self.canvas.create_text(
                x + slot_width // 2, header_height - 15,
                text=time_str,
                font=('SF Pro', 9),
                fill='#666666'
            )
            
    def draw_today_marker(self):
        """Draw today marker line"""
        today_x = self.timeline_manager.get_today_x()
        self.canvas.create_line(
            today_x, 0, today_x, 10000,
            fill=config.COLORS['today_marker'],
            width=2,
            tags='today_marker'
        )
        
    def draw_task(self, task: Task):
        """Draw a task with its phases"""
        row_y = self.timeline_manager.get_row_y(task.row_position)
        row_height = config.TIMELINE['row_height']
        bar_height = config.TIMELINE['task_bar_height']
        
        # Draw task name label
        self.canvas.create_text(
            10, row_y + row_height // 2,
            text=task.name,
            font=('SF Pro', 11, 'bold'),
            fill='#333333',
            anchor=tk.W,
            tags=f'task_{task.task_id}'
        )
        
        # Draw phases
        for phase in task.phases:
            self.draw_phase(phase, row_y, bar_height)
            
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
        
        # Draw phase name
        self.canvas.create_text(
            (x1 + x2) // 2, (y1 + y2) // 2,
            text=f"{phase.phase_name} ({phase.progress}%)",
            font=('SF Pro', 9),
            fill='white',
            tags=f'phase_text_{phase.phase_id}'
        )
        
        # Draw checkpoints
        for cp in phase.checkpoints:
            cp_x = self.timeline_manager.date_to_x(cp.date, cp.time)
            marker_color = '#7ED321' if cp.completed else '#F5A623'
            self.canvas.create_oval(
                cp_x - 4, y1 - 8, cp_x + 4, y1,
                fill=marker_color,
                outline='white',
                width=2,
                tags=f'checkpoint_{cp.checkpoint_id}'
            )
            
    def on_canvas_configure(self, event):
        """Handle canvas resize"""
        self.draw_timeline()
        
    def on_canvas_click(self, event):
        """Handle canvas click"""
        # Get clicked item
        items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        if items:
            tags = self.canvas.gettags(items[0])
            for tag in tags:
                if tag.startswith('task_'):
                    task_id = tag.replace('task_', '')
                    task = self.task_manager.get_task_by_id(task_id)
                    if task:
                        self.show_task_dialog(task)
                        return
                        
    def update_scroll_region(self):
        """Update canvas scroll region"""
        bbox = self.canvas.bbox('all')
        if bbox:
            self.canvas.configure(scrollregion=bbox)
            
    def on_search_change(self):
        """Handle search input change"""
        query = self.search_var.get()
        # For now, just redraw (in full implementation, would filter)
        self.draw_timeline()
        self.status_bar.config(text=f"Search: {query}" if query else "Ready")
        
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
        dialog.geometry("600x500")
        dialog.transient(self)
        dialog.grab_set()
        
        # Task name
        ttk.Label(dialog, text="Task Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_var = tk.StringVar(value=task.name if task else "")
        ttk.Entry(dialog, textvariable=name_var, width=40).grid(row=0, column=1, padx=10, pady=5)
        
        # Priority
        ttk.Label(dialog, text="Priority:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        priority_var = tk.StringVar(value=task.priority if task else "Medium")
        ttk.Combobox(dialog, textvariable=priority_var, values=config.TASK['priorities'], width=15).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Urgency
        ttk.Label(dialog, text="Urgency:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        urgency_var = tk.StringVar(value=task.urgency if task else "Medium")
        ttk.Combobox(dialog, textvariable=urgency_var, values=config.TASK['urgencies'], width=15).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Description
        ttk.Label(dialog, text="Description:").grid(row=3, column=0, sticky=tk.NW, padx=10, pady=5)
        desc_text = tk.Text(dialog, width=40, height=4)
        desc_text.grid(row=3, column=1, padx=10, pady=5)
        if task:
            desc_text.insert('1.0', task.description)
            
        # Phase section
        ttk.Label(dialog, text="Phases:", font=('SF Pro', 11, 'bold')).grid(row=4, column=0, columnspan=2, sticky=tk.W, padx=10, pady=(15, 5))
        
        # Simple phase entry
        phase_frame = ttk.Frame(dialog)
        phase_frame.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky=tk.W)
        
        ttk.Label(phase_frame, text="Phase Name:").grid(row=0, column=0, sticky=tk.W, padx=5)
        phase_name_var = tk.StringVar(value="Phase 1")
        ttk.Entry(phase_frame, textvariable=phase_name_var, width=20).grid(row=0, column=1, padx=5)
        
        ttk.Label(phase_frame, text="Start:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        start_date_var = tk.StringVar(value=get_today())
        ttk.Entry(phase_frame, textvariable=start_date_var, width=15).grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(phase_frame, text="End:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        end_date_var = tk.StringVar(value=get_today())
        ttk.Entry(phase_frame, textvariable=end_date_var, width=15).grid(row=2, column=1, padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def save_task():
            name = name_var.get().strip()
            if not name:
                messagebox.showerror("Error", "Task name cannot be empty")
                return
                
            if task:
                # Update existing task
                task.name = name
                task.priority = priority_var.get()
                task.urgency = urgency_var.get()
                task.description = desc_text.get('1.0', 'end-1c')
            else:
                # Create new task
                new_task = Task(
                    name=name,
                    priority=priority_var.get(),
                    urgency=urgency_var.get(),
                    description=desc_text.get('1.0', 'end-1c'),
                    row_position=len(self.task_manager.tasks)
                )
                
                # Add phase
                phase = Phase(
                    phase_name=phase_name_var.get(),
                    start_date=start_date_var.get(),
                    end_date=end_date_var.get(),
                    color=config.COLORS['phase_default'][0]
                )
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
    def zoom_in(self):
        """Zoom in"""
        self.timeline_manager.zoom_in()
        self.zoom_label.config(text=f"Zoom: {int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def zoom_out(self):
        """Zoom out"""
        self.timeline_manager.zoom_out()
        self.zoom_label.config(text=f"Zoom: {int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def zoom_reset(self):
        """Reset zoom"""
        self.timeline_manager.reset_zoom()
        self.zoom_label.config(text=f"Zoom: {int(self.timeline_manager.zoom_level * 100)}%")
        self.draw_timeline()
        
    def jump_to_today(self):
        """Jump to today's date"""
        today_x = self.timeline_manager.get_today_x()
        canvas_width = self.canvas.winfo_width()
        # Scroll to center today
        self.canvas.xview_moveto((today_x - canvas_width // 2) / (today_x + canvas_width))
        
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
        # Create sample task 1
        task1 = Task(
            name="Project Alpha",
            priority="High",
            urgency="High",
            description="Main project with multiple phases",
            row_position=0
        )
        
        # Add phases to task 1
        today = datetime.now()
        phase1 = Phase(
            phase_name="Planning",
            start_date=(today - timedelta(days=3)).strftime('%Y-%m-%d'),
            end_date=(today + timedelta(days=2)).strftime('%Y-%m-%d'),
            color="#4A90E2",
            progress=60
        )
        phase1.add_checkpoint(Checkpoint("Review", today.strftime('%Y-%m-%d'), "PM", True))
        task1.add_phase(phase1)
        
        phase2 = Phase(
            phase_name="Development",
            start_date=(today + timedelta(days=3)).strftime('%Y-%m-%d'),
            end_date=(today + timedelta(days=10)).strftime('%Y-%m-%d'),
            color="#7ED321",
            progress=20
        )
        task1.add_phase(phase2)
        
        self.task_manager.add_task(task1, add_to_undo=False)
        
        # Create sample task 2
        task2 = Task(
            name="Project Beta",
            priority="Medium",
            urgency="Medium",
            description="Secondary project",
            row_position=1
        )
        
        phase3 = Phase(
            phase_name="Research",
            start_date=(today - timedelta(days=1)).strftime('%Y-%m-%d'),
            end_date=(today + timedelta(days=5)).strftime('%Y-%m-%d'),
            color="#F5A623",
            progress=40
        )
        task2.add_phase(phase3)
        
        self.task_manager.add_task(task2, add_to_undo=False)
        
        # Draw timeline
        self.draw_timeline()


def main():
    """Main entry point"""
    app = TaskTimelinePlanner()
    app.mainloop()


if __name__ == "__main__":
    main()
