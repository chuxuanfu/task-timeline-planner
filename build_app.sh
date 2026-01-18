#!/bin/bash
# Build script for Task Timeline Planner macOS App

echo "Building Task Timeline Planner App..."

# Check if py2app is installed
if ! python3 -c "import py2app" 2>/dev/null; then
    echo "Installing py2app..."
    pip3 install py2app
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist

# Build the app
echo "Building macOS application..."
python3 setup.py py2app

# Check if build was successful
if [ -d "dist/Task Timeline Planner.app" ]; then
    echo ""
    echo "✅ Build successful!"
    echo ""
    echo "Application created at: dist/Task Timeline Planner.app"
    echo ""
    echo "To install:"
    echo "1. Copy 'dist/Task Timeline Planner.app' to /Applications/"
    echo "2. Right-click any .json file → Get Info"
    echo "3. Under 'Open with:', select 'Task Timeline Planner.app'"
    echo "4. Click 'Change All...' to set as default for all .json files"
    echo ""
    echo "Or run: open dist/Task\ Timeline\ Planner.app"
else
    echo "❌ Build failed. Check errors above."
    exit 1
fi
