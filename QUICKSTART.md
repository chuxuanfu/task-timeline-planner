# Quick Start Guide - Task Timeline Planner

## Installation

### Prerequisites
- Python 3.8 or higher (comes with macOS)
- tkinter (included with Python on macOS)

### Setup Steps

1. **Navigate to the project directory:**
   ```bash
   cd ~/Desktop/task-timeline-planner
   ```

2. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```
   
   Or install directly:
   ```bash
   pip3 install python-dateutil
   ```

3. **Run the application:**
   ```bash
   python3 main.py
   ```

## First Steps

### When the Application Opens

You'll see a timeline with two sample tasks already loaded to demonstrate the features:
- **Project Alpha** - A high-priority project with multiple phases
- **Project Beta** - A medium-priority marketing campaign

### Basic Operations

#### Creating a New Task
1. Click the **"➕ New Task"** button in the toolbar
2. Fill in the task details:
   - Task Name (required)
   - Priority (High/Medium/Low)
   - Urgency (High/Medium/Low)
   - Description (optional)
3. Add a phase:
   - Phase Name
   - Start Date (YYYY-MM-DD format)
   - End Date (YYYY-MM-DD format)
4. Click **"Save"**

#### Viewing the Timeline
- **Horizontal axis**: Continuous timeline with dates
- **Each date is split into**: AM and PM slots
- **Vertical axis**: Different tasks (one per row)
- **Colored bars**: Task phases with progress indicators
- **Red vertical line**: Today's date marker
- **Gray background**: Weekends

#### Zooming
- **Zoom In**: Click "🔍+" or press `Cmd++`
- **Zoom Out**: Click "🔍-" or press `Cmd+-`
- **Reset Zoom**: Click "Reset" or press `Cmd+0`

#### Navigation
- **Scroll**: Use trackpad or mouse to scroll horizontally/vertically
- **Jump to Today**: Click "📅 Today" or press `Cmd+T`
- **Search**: Type in the search box to filter tasks

#### Editing a Task
1. Click on any task bar in the timeline
2. Edit the details in the dialog
3. Click "Save"

#### Saving Your Work
- **Save**: Press `Cmd+S` or File → Save
- **Save As**: Press `Cmd+Shift+S` or File → Save As
- **Auto-save**: Enabled by default (every 5 minutes)

#### Opening a Project
1. Press `Cmd+O` or File → Open
2. Navigate to your JSON file
3. Select and open

## Understanding the Timeline

### Date Format
Dates are displayed as: `MM-DD-YYYY DayName`
Example: `01-17-2026 Friday`

### Time Slots
Each date has two slots:
- **AM**: Morning (00:00 - 11:59)
- **PM**: Afternoon/Evening (12:00 - 23:59)

### Task Phases
- **Colored bars**: Each phase has a unique color
- **Progress overlay**: Darker shading shows completion percentage
- **Phase name**: Displayed on the bar with progress %

### Markers
- **Circles**: Checkpoints (green = completed, orange = pending)
- **Today line**: Red vertical line showing current date/time

## Keyboard Shortcuts

### File Operations
- `Cmd+N` - New Task
- `Cmd+O` - Open File
- `Cmd+S` - Save
- `Cmd+Shift+S` - Save As
- `Cmd+Q` - Quit

### Edit Operations
- `Cmd+Z` - Undo
- `Cmd+Y` - Redo
- `Delete` - Delete Selected Task

### View Operations
- `Cmd++` - Zoom In
- `Cmd+-` - Zoom Out
- `Cmd+0` - Reset Zoom
- `Cmd+T` - Jump to Today
- `Cmd+F` - Focus Search

## File Format

Projects are saved as JSON files. You can:
- Save to any location on your Mac
- Save to iCloud Drive for automatic sync
- Save to Dropbox for sharing with others
- Open the same file on different Macs

### Recommended Locations
- **iCloud Drive**: `~/Library/Mobile Documents/com~apple~CloudDocs/`
- **Dropbox**: `~/Dropbox/`
- **Documents**: `~/Documents/TaskTimeline/`

## Sample Data

A sample project is included at:
```
data/sample_project.json
```

Open it to see a fully configured project with:
- Multiple tasks
- Multi-phase workflows
- Checkpoints and reminders
- Progress tracking

## Tips for Best Results

1. **Use Phases**: Break large tasks into manageable phases
2. **Set Realistic Dates**: Use actual calendar dates for better planning
3. **Track Progress**: Update progress percentages regularly
4. **Use Colors**: Assign consistent colors to similar work types
5. **Save Often**: Use `Cmd+S` frequently (or rely on auto-save)
6. **Zoom Appropriately**: 
   - Zoom out for overview planning
   - Zoom in for detailed day-to-day work

## Troubleshooting

### Application Won't Start
```bash
# Check Python version (should be 3.8+)
python3 --version

# Reinstall dependencies
pip3 install --force-reinstall python-dateutil
```

### Can't See Timeline
- Try resizing the window
- Click "Reset" to reset zoom level
- Create a new task to populate the timeline

### File Won't Open
- Verify it's a valid JSON file
- Check file permissions
- Try opening the sample project first

### Keyboard Shortcuts Not Working
- Make sure the application window is focused
- On macOS, use `Command` key (not `Control`)

## Next Steps

1. **Create Your First Real Task**
   - Click "➕ New Task"
   - Add your actual project details
   - Set realistic dates

2. **Organize Your Tasks**
   - Add multiple phases for complex projects
   - Set checkpoints for important milestones
   - Use priority and urgency to organize

3. **Save Your Project**
   - Choose a meaningful filename
   - Save to a synced location (iCloud/Dropbox)
   - Set up regular backups

4. **Explore Features**
   - Try different zoom levels
   - Use search to find tasks
   - Experiment with the timeline view

## Getting Help

- Check the full README.md for detailed documentation
- Review the architecture plan in `plans/` directory
- Examine the sample project for examples

## Sharing Your Timeline

To share with others:
1. Save your project file
2. Copy to shared location (iCloud/Dropbox)
3. Share the file path with team members
4. They can open it on their Mac with the same application

---

**Enjoy planning your tasks!** 🎯
