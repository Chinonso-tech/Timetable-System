A timetable system built from the Babcock University School of Computing **2026/2027 First Semester Teaching Timetable**. It lets you browse, filter and export the timetable by day, venue, level, course and lecturer.

The project contains **two versions** of the same application:

| Version | Language | GUI | Folder |
|---------|----------|-----|--------|
| Java (main) | Java 8+ | Swing | `java/` |
| Python | Python 3.8+ | Tkinter | `src/` |

## Features

- Loads the full timetable (459 entries, Monday to Friday)
- Filters by day, venue, level (100 to 400), course code and lecturer
- Live search box and sortable columns
- Statistics window (entries per day, busiest venues and courses)
- Export to Excel (Java: Excel-compatible CSV; Python: `.xlsx`) and PDF (Python)
- A final polished Excel workbook with a summary sheet, a full data sheet and one grid sheet per day, in the layout of the original template

## Project Structure

```
TimetableSystem/
├── java/                         Java Swing version
│   ├── src/
│   │   ├── TimetableApp.java     Main GUI
│   │   ├── TimetableData.java    CSV loading and filtering logic
│   │   └── TimetableEntry.java   Data model
│   ├── data/                     CSV and Excel files used by the Java app
│   ├── compile_and_run.bat       One-click run (Windows)
│   ├── compile_and_run.sh        One-click run (Linux/Mac)
│   └── README.md                 Java-specific notes
├── src/
│   └── timetable_app.py          Python GUI version
├── data/
│   ├── original_babcock_timetable.xlsx
│   ├── structured_timetable.xlsx
│   ├── FINAL_Babcock_Timetable_2026_2027.xlsx
│   ├── timetable_data.csv
│   └── timetable_entries.json
├── exports/                      Sample Excel and PDF exports
├── docs/Documentation.md         Extra documentation
├── screenshots/                  GUI screenshots
├── run_app.py                    Python launcher
├── requirements.txt              Python dependencies
└── README.md
```

## How to Run the Java Version

**Requirement:** JDK 8 or higher 

```bash
cd java
javac -encoding UTF-8 -d bin src/*.java
java -cp bin TimetableApp
```

Or use the scripts: double-click `compile_and_run.bat` on Windows, or run `./compile_and_run.sh` on Linux/Mac. No external libraries are needed.

## Data Source

The data comes from *School of Computing 2026/2027 First Semester Teaching Timetable* (sheets: Monday, Tuesday, Wednesday, Thursday, Friday). It was cleaned and converted into CSV, JSON and structured Excel files so the applications can use it.

## Technologies Used

- Java
- CSV, JSON and Excel for data

## Author

Oguejiofor Chinonso, 25/2967.
