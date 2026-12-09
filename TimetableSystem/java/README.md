# Babcock University Course-Venue-Lecturers Timetable System (Java)

**Pure Java Swing Application** – works with Notepad++ + JDK (no Maven, no extra libraries).

## Requirements

- Java Development Kit (JDK) 8 or higher  
  Download: https://adoptium.net/  (or install via `sudo apt install openjdk-17-jdk`)

## How to Compile & Run (Notepad++ / Command Prompt)

### Windows
1. Open Command Prompt
2. Go to this folder:
   ```
   cd path\to\TimetableSystem\java
   ```
3. Double-click `compile_and_run.bat`  
   **OR** type:
   ```
   compile_and_run.bat
   ```

### Manual commands (Windows / Linux / Mac)
```bash
cd TimetableSystem/java
javac -encoding UTF-8 -d bin src/*.java
java -cp bin TimetableApp
```

### Linux / Mac
```bash
chmod +x compile_and_run.sh
./compile_and_run.sh
```

## Project Files

```
java/
├── src/
│   ├── TimetableEntry.java   ← Data model
│   ├── TimetableData.java    ← Loads CSV & filtering logic
│   └── TimetableApp.java     ← Main GUI (Swing)
├── data/
│   ├── timetable_data.csv                      ← Data used by the app
│   └── FINAL_Babcock_Timetable_2026_2027.xlsx  ← Final polished Excel
├── bin/                      ← Compiled .class files (created on compile)
├── compile_and_run.bat       ← Windows one-click
├── compile_and_run.sh        ← Linux/Mac one-click
└── README.md
```

## Features

- Full official timetable loaded (459 entries)
- Filters: Day, Venue, Level, Course Code, Lecturer
- Live search box
- Sortable table (click column headers)
- **Export to Excel-compatible CSV** (opens perfectly in Microsoft Excel)
- Statistics window
- About dialog

## Final Excel Spreadsheet

The file  
`data/FINAL_Babcock_Timetable_2026_2027.xlsx`  

contains:

| Sheet       | Content                                      |
|-------------|----------------------------------------------|
| Summary     | Title + statistics                           |
| Full Data   | All 459 entries in clean tabular form (filterable) |
| Monday      | Grid layout matching original template       |
| Tuesday     | Grid layout                                  |
| Wednesday   | Grid layout                                  |
| Thursday    | Grid layout                                  |
| Friday      | Grid layout                                  |

Open it directly with Microsoft Excel or LibreOffice Calc.

## Notes for Notepad++ Users

1. Install JDK and add it to PATH.
2. In Notepad++ you can open the three `.java` files, edit if needed, then compile from the terminal as shown above.
3. No external JAR files are required – pure JDK only.

## Assignment Coverage

- Designed and implemented a Course-Venue-Lecturers Timetable System
- Based on the official Babcock University timetable template
- GUI (Java Swing)
- Export to Excel format (CSV that Excel opens + final polished .xlsx provided)
- Ready to zip and upload to GitHub together with screenshots
