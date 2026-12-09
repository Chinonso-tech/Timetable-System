@echo off
REM ============================================================
REM  Babcock University Timetable System - Compile & Run (Windows)
REM  Double-click this file or run from Command Prompt
REM ============================================================

echo.
echo  Compiling Java sources...
echo.

if not exist bin mkdir bin

javac -d bin src\*.java
if errorlevel 1 (
    echo.
    echo  COMPILATION FAILED. Make sure JDK is installed and in PATH.
    echo  Download JDK from: https://adoptium.net/
    pause
    exit /b 1
)

echo  Compilation successful.
echo.
echo  Starting Timetable System...
echo.

java -cp bin TimetableApp

pause
