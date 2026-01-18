# Building Task Timeline Planner as a Standalone macOS Application

This guide will help you create a standalone macOS application that can open `.json` files directly.

## Prerequisites

1. Python 3.8 or higher
2. pip (Python package installer)

## Build Instructions

### Step 1: Install py2app

```bash
cd ~/task-timeline-planner
pip3 install py2app
```

### Step 2: Make the build script executable

```bash
chmod +x build_app.sh
```

### Step 3: Build the application

```bash
./build_app.sh
```

This will create a `Task Timeline Planner.app` in the `dist/` folder.

## Installation

### Option 1: Install to Applications folder

```bash
cp -r "dist/Task Timeline Planner.app" /Applications/
```

### Option 2: Use from dist folder

You can run the app directly from the `dist/` folder:

```bash
open "dist/Task Timeline Planner.app"
```

## Setting Up File Associations

To make `.json` files open with Task Timeline Planner by default:

### Method 1: Using Finder (Recommended)

1. Find any `.json` file in Finder
2. Right-click (or Control-click) on the file
3. Select **Get Info**
4. Under **Open with:**, click the dropdown
5. Select **Task Timeline Planner.app**
6. Click **Change All...** to apply to all `.json` files
7. Click **Continue** to confirm

### Method 2: Using Command Line

```bash
# Set Task Timeline Planner as default for .json files
duti -s com.taskplanner.app .json all
```

(Note: You may need to install `duti` first: `brew install duti`)

## Usage

### Opening Files

**Method 1: Double-click**
- Double-click any `.json` file to open it in Task Timeline Planner

**Method 2: Right-click**
- Right-click a `.json` file
- Select **Open With** → **Task Timeline Planner**

**Method 3: Drag and Drop**
- Drag a `.json` file onto the Task Timeline Planner app icon

**Method 4: Command Line**
```bash
open -a "Task Timeline Planner" /path/to/your/file.json
```

**Method 5: Start Fresh**
- Launch Task Timeline Planner without a file to start a new project

## Troubleshooting

### App won't open (Security Warning)

If macOS blocks the app:

1. Go to **System Preferences** → **Security & Privacy**
2. Click **Open Anyway** next to the blocked app message
3. Or, remove the quarantine attribute:
   ```bash
   xattr -cr "/Applications/Task Timeline Planner.app"
   ```

### Build fails

If the build fails, try:

```bash
# Clean previous builds
rm -rf build dist

# Reinstall py2app
pip3 uninstall py2app
pip3 install py2app

# Try building again
./build_app.sh
```

### App crashes on launch

Check the Console app for error messages:
1. Open **Console.app**
2. Search for "Task Timeline Planner"
3. Look for error messages

## Alternative: Create an Alias/Shortcut

If you prefer not to build an app, create a command-line alias:

```bash
# Add to ~/.zshrc or ~/.bash_profile
alias task-planner='python3 ~/task-timeline-planner/main.py'

# Usage:
task-planner                          # Start new project
task-planner /path/to/project.json    # Open existing project
```

## Features

Once installed, the Task Timeline Planner app can:

✅ Open `.json` project files by double-clicking
✅ Start new projects from the app
✅ Save and auto-save projects
✅ Edit tasks, phases, checkpoints, and reminders
✅ View timeline with zoom and scroll
✅ Export projects as `.json` files

## Uninstallation

To remove the app:

```bash
# Remove from Applications
rm -rf "/Applications/Task Timeline Planner.app"

# Remove build files
cd ~/task-timeline-planner
rm -rf build dist
```

## Notes

- The app is self-contained and includes all dependencies
- Project files are standard JSON format
- You can still use the Python script directly: `python3 main.py`
- The app size will be ~50-100MB due to bundled Python runtime

## Support

For issues or questions, check the project documentation:
- `README.md` - User guide
- `PROGRESS.md` - Feature status
- `SESSION_HANDOFF.md` - Technical details
