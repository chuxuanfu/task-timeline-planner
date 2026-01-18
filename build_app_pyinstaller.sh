#!/bin/bash
# Build script using PyInstaller (more reliable than py2app)

echo "Building Tasks with PyInstaller..."

# Check if pyinstaller is installed
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "Installing PyInstaller..."
    pip3 install pyinstaller
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.spec

# Build the app using onedir mode (more reliable for macOS)
echo "Building macOS application..."
pyinstaller --name="Tasks" \
    --windowed \
    --onedir \
    --add-data="config.py:." \
    --add-data="models:models" \
    --add-data="managers:managers" \
    --add-data="utils:utils" \
    --hidden-import=tkinter \
    --hidden-import=tkinter.filedialog \
    --hidden-import=tkinter.messagebox \
    --hidden-import=tkinter.ttk \
    --osx-bundle-identifier=com.tasks.app \
    main.py

# Fix permissions and sign the app
if [ -d "dist/Tasks.app" ]; then
    echo ""
    echo "Fixing permissions and signing..."
    xattr -cr "dist/Tasks.app"
    codesign --force --deep --sign - "dist/Tasks.app"
    
    echo ""
    echo "✅ Build successful!"
    echo ""
    echo "Application created at: dist/Tasks.app"
    echo ""
    echo "To install:"
    echo "  cp -r 'dist/Tasks.app' /Applications/"
    echo ""
    echo "To test:"
    echo "  open 'dist/Tasks.app'"
else
    echo "❌ Build failed. Check output above."
    exit 1
fi
