# Task Timeline Planner

A Python-based task timeline calendar/planner with a modern, minimalist GUI for managing multiple parallel tasks with phases, checkpoints, and progress tracking.

## Features

- **Continuous Timeline**: Horizontal timeline with AM/PM time slots for each date
- **Multi-Phase Tasks**: Define multiple phases per task with custom colors
- **Progress Tracking**: Track overall and per-phase progress (0-100%)
- **Checkpoints & Reminders**: Set critical checkpoints and reminders
- **Zoom Functionality**: Zoom in/out for detailed or high-level views
- **Drag-and-Drop**: Reschedule tasks by dragging them on the timeline
- **Keyboard Shortcuts**: Full keyboard navigation and shortcuts
- **Auto-Save**: Automatic saving every 5 minutes with backup system
- **Search & Filter**: Find and filter tasks by various criteria
- **Export**: Export timeline to PDF or PNG
- **Undo/Redo**: Complete undo/redo support for all operations
- **Modern UI**: Built with CustomTkinter for a beautiful, modern interface
- **Cross-Mac Sharing**: Save to JSON files for easy sharing via iCloud/Dropbox

## Requirements

- Python 3.8 or higher
- macOS (tested on macOS 11+)

## Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd task-timeline-planner
   ```

3. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

### Basic Operations

#### Creating a Task
1. Click "Add Task" or press `Cmd+N`
2. Enter task details (name, priority, urgency)
3. Add phases with start/end dates
4. Set checkpoints and reminders
5. Choose colors for each phase
6. Click "Save"

#### Editing a Task
1. Click on a task bar in the timeline
2. Modify details in the task editor panel
3. Click "Save" to apply changes

#### Rescheduling Tasks
1. Click and drag a task bar on the timeline
2. Drop it at the new date/time
3. The task will snap to AM/PM boundaries

#### Tracking Progress
1. Select a task
2. Use the progress slider to update completion percentage
3. Add notes about progress
4. Progress is automatically saved

### Keyboard Shortcuts

#### File Operations
- `Cmd+N` - New Task
- `Cmd+O` - Open File
- `Cmd+S` - Save
- `Cmd+Shift+S` - Save As
- `Cmd+W` - Close Window
- `Cmd+Q` - Quit

#### Edit Operations
- `Cmd+Z` - Undo
- `Cmd+Shift+Z` or `Cmd+Y` - Redo
- `Cmd+C` - Copy Task
- `Cmd+V` - Paste Task
- `Cmd+X` - Cut Task
- `Delete` - Delete Selected Task

#### View Operations
- `Cmd++` - Zoom In
- `Cmd+-` - Zoom Out
- `Cmd+0` - Reset Zoom
- `Cmd+T` - Jump to Today
- `Cmd+F` - Search

#### Navigation
- Arrow Keys - Navigate tasks
- Space - Toggle task selection
- Enter - Edit selected task
- Esc - Cancel/Close dialog

### Timeline Navigation

- **Scroll Horizontally**: Use trackpad or mouse wheel to scroll through dates
- **Scroll Vertically**: Scroll through multiple tasks
- **Zoom**: Use zoom buttons or keyboard shortcuts to adjust detail level
- **Today Marker**: Red vertical line shows current date/time
- **Weekend Highlighting**: Weekends have subtle background color

### Saving and Sharing

#### Saving Your Project
1. Click "File" → "Save" or press `Cmd+S`
2. Choose a location (recommend iCloud Drive or Dropbox for sharing)
3. File is saved as JSON format

#### Auto-Save
- Project automatically saves every 5 minutes
- Backups are created before each save
- Last 5 backups are kept in the `data/backups` folder

#### Sharing Across Macs
1. Save your project to iCloud Drive or Dropbox
2. On another Mac, open the application
3. Click "File" → "Open" or press `Cmd+O`
4. Navigate to the shared file location
5. Open the JSON file

### Exporting

#### Export to PNG
1. Click "Export" → "Export to PNG"
2. Choose to export visible area or entire timeline
3. Select save location
4. High-resolution PNG is generated

#### Export to PDF
1. Click "Export" → "Export to PDF"
2. Select save location
3. Multi-page PDF is generated with timeline

## Project Structure

```
task-timeline-planner/
├── main.py                 # Application entry point
├── config.py              # Configuration constants
├── requirements.txt       # Python dependencies
├── models/               # Data models
├── managers/             # Business logic
├── ui/                   # User interface components
├── utils/                # Utility functions
├── data/                 # Data files and backups
└── tests/                # Unit tests
```

## Data Format

Projects are saved as JSON files with the following structure:
- Metadata (version, dates)
- Timeline settings (zoom, view range)
- Tasks with phases, checkpoints, reminders, and progress

Example:
```json
{
  "metadata": {
    "version": "1.0",
    "created_date": "2026-01-17T00:00:00Z"
  },
  "tasks": [
    {
      "id": "task_001",
      "name": "Project Alpha",
      "priority": "high",
      "phases": [...]
    }
  ]
}
```

## Tips and Best Practices

1. **Use Phases**: Break large tasks into phases for better tracking
2. **Set Checkpoints**: Mark important milestones in each phase
3. **Color Coding**: Use consistent colors for similar types of work
4. **Regular Updates**: Update progress regularly for accurate tracking
5. **Save to Cloud**: Save to iCloud/Dropbox for automatic backup and sharing
6. **Use Filters**: Filter tasks to focus on high-priority items
7. **Zoom Levels**: Use different zoom levels for planning vs. execution

## Troubleshooting

### Application Won't Start
- Ensure Python 3.8+ is installed: `python3 --version`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check for error messages in the terminal

### File Won't Open
- Verify the file is a valid JSON file
- Check file permissions
- Try opening a backup from `data/backups/`

### Performance Issues
- Reduce number of visible tasks using filters
- Close other applications to free up memory
- Reduce zoom level for better performance

### Auto-Save Not Working
- Check disk space availability
- Verify write permissions in the project directory
- Check `data/backups/` folder exists

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black .
```

### Linting
```bash
pylint *.py models/ managers/ ui/ utils/
```

## Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the documentation
- Review existing issues for solutions

## Roadmap

Future enhancements planned:
- Dark mode support
- Calendar integration (iCal)
- Notification system
- Collaborative editing
- Mobile companion app
- Template library
- Analytics dashboard

## Acknowledgments

Built with:
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI framework
- [Pillow](https://python-pillow.org/) - Image processing
- [python-dateutil](https://dateutil.readthedocs.io/) - Date handling

## Version History

### 1.0.0 (2026-01-17)
- Initial release
- Core timeline functionality
- Multi-phase task support
- Progress tracking
- Drag-and-drop rescheduling
- Keyboard shortcuts
- Auto-save and backups
- Search and filtering
- Export to PDF/PNG
- Undo/redo support

---

Made with ❤️ for better task management
