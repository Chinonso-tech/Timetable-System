#!/bin/bash
# ============================================================
#  Babcock University Timetable System - Compile & Run (Linux/Mac)
# ============================================================

echo ""
echo " Compiling Java sources..."
echo ""

mkdir -p bin

javac -d bin src/*.java
if [ $? -ne 0 ]; then
    echo ""
    echo " COMPILATION FAILED. Make sure JDK is installed."
    echo "   sudo apt install openjdk-17-jdk   (Ubuntu/Debian)"
    exit 1
fi

echo " Compilation successful."
echo ""
echo " Starting Timetable System..."
echo ""

java -cp bin TimetableApp
