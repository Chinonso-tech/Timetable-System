#!/usr/bin/env python3
"""Launcher for the Timetable System GUI."""
import sys
from pathlib import Path

# Ensure src is on path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from timetable_app import main

if __name__ == "__main__":
    main()
