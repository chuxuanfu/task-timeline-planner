#!/bin/bash
# Quick launcher for Task Timeline Planner
# Usage: ./run.sh [optional-file.json]

cd "$(dirname "$0")"

if [ -n "$1" ]; then
    echo "Opening Task Timeline Planner with file: $1"
    python3 main.py "$1"
else
    echo "Starting Task Timeline Planner..."
    python3 main.py
fi
