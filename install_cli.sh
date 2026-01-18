#!/bin/bash
# Install Tasks as a CLI command (no sudo required)

echo "Installing Tasks CLI command..."

# Create local bin directory if it doesn't exist
mkdir -p "$HOME/.local/bin"

# Create the CLI script
CLI_SCRIPT="$HOME/.local/bin/tasks"

echo "Creating CLI command at $CLI_SCRIPT..."
cat > "$CLI_SCRIPT" << 'EOF'
#!/bin/bash
# Tasks CLI launcher

# Path to the main.py file
TASKS_DIR="$HOME/task-timeline-planner"
MAIN_PY="$TASKS_DIR/main.py"

# Check if main.py exists
if [ ! -f "$MAIN_PY" ]; then
    echo "Error: Tasks not found at $TASKS_DIR"
    echo "Please ensure task-timeline-planner is in your home directory"
    exit 1
fi

# Run the application
cd "$TASKS_DIR"
python3 "$MAIN_PY" "$@"
EOF

# Make it executable
chmod +x "$CLI_SCRIPT"

# Add to PATH if not already there
SHELL_RC=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
elif [ -f "$HOME/.bash_profile" ]; then
    SHELL_RC="$HOME/.bash_profile"
fi

if [ -n "$SHELL_RC" ]; then
    # Check if PATH already includes .local/bin
    if ! grep -q '.local/bin' "$SHELL_RC"; then
        echo "" >> "$SHELL_RC"
        echo '# Add local bin to PATH for Tasks CLI' >> "$SHELL_RC"
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_RC"
        echo "Added ~/.local/bin to PATH in $SHELL_RC"
    fi
fi

# Verify installation
if [ -f "$CLI_SCRIPT" ] && [ -x "$CLI_SCRIPT" ]; then
    echo ""
    echo "✅ Installation successful!"
    echo ""
    echo "CLI command installed at: $CLI_SCRIPT"
    echo ""
    echo "To use immediately, run:"
    echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo ""
    echo "Or restart your terminal, then use:"
    echo "  tasks              # Start new project"
    echo "  tasks file.json    # Open existing project"
    echo ""
else
    echo "❌ Installation failed"
    exit 1
fi
