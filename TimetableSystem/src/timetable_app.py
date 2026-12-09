#!/usr/bin/env python3
"""
Babcock University Course-Venue-Lecturers Timetable System
GUI Application for viewing, filtering, and exporting the teaching timetable.

Assignment: Design and implement a Course-Venue-Lecturers Timetable System
using the Babcock University timetable scheduling template.
Features:
- Load and display the official School of Computing 2026/2027 First Semester Timetable
- Filter by Day, Venue, Level, Course, Lecturer
- Search functionality
- Export filtered or full timetable to Excel and PDF
- View statistics
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from pathlib import Path
from collections import defaultdict
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    openpyxl = None

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
except ImportError:
    reportlab = None

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"
JSON_PATH = DATA_DIR / "timetable_entries.json"
ORIGINAL_XLSX = DATA_DIR / "original_babcock_timetable.xlsx"
STRUCTURED_XLSX = DATA_DIR / "structured_timetable.xlsx"

TIME_SLOTS = [
    "7-7:50", "8-8:50", "9-9:50", "10-10:50", "11-11:50",
    "12-12:50", "1-2:00", "2-2:50", "3-3:50", "4-4:50", "5-5:50"
]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


class TimetableApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Babcock University - Course-Venue-Lecturers Timetable System")
        self.root.geometry("1280x800")
        self.root.minsize(1000, 600)

        # Data
        self.entries = []
        self.filtered_entries = []
        self.load_data()

        # Styles
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground="#1F4E79")
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=22)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        self.create_widgets()
        self.apply_filters()

    def load_data(self):
        if JSON_PATH.exists():
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                self.entries = json.load(f)
        else:
            messagebox.showerror("Data Error", f"Could not find data file:\n{JSON_PATH}")
            self.entries = []

    def create_widgets(self):
        # Top frame - Title and stats
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill=tk.X)

        ttk.Label(
            top,
            text="Babcock University School of Computing\n2026/2027 First Semester Teaching Timetable System",
            style="Title.TLabel",
            justify=tk.CENTER
        ).pack()

        self.stats_var = tk.StringVar()
        ttk.Label(top, textvariable=self.stats_var, font=("Segoe UI", 9)).pack(pady=4)

        # Filter frame
        filter_frame = ttk.LabelFrame(self.root, text="Filters & Search", padding=8)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        # Row 1 of filters
        row1 = ttk.Frame(filter_frame)
        row1.pack(fill=tk.X, pady=2)

        ttk.Label(row1, text="Day:").pack(side=tk.LEFT, padx=(0, 4))
        self.day_var = tk.StringVar(value="All")
        day_cb = ttk.Combobox(row1, textvariable=self.day_var, values=["All"] + DAYS, width=12, state="readonly")
        day_cb.pack(side=tk.LEFT, padx=(0, 12))
        day_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())

        ttk.Label(row1, text="Venue:").pack(side=tk.LEFT, padx=(0, 4))
        venues = sorted(set(e["venue"] for e in self.entries))
        self.venue_var = tk.StringVar(value="All")
        venue_cb = ttk.Combobox(row1, textvariable=self.venue_var, values=["All"] + venues, width=22, state="readonly")
        venue_cb.pack(side=tk.LEFT, padx=(0, 12))
        venue_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())

        ttk.Label(row1, text="Level:").pack(side=tk.LEFT, padx=(0, 4))
        levels = sorted(set(e["level"] for e in self.entries))
        self.level_var = tk.StringVar(value="All")
        level_cb = ttk.Combobox(row1, textvariable=self.level_var, values=["All"] + levels, width=12, state="readonly")
        level_cb.pack(side=tk.LEFT, padx=(0, 12))
        level_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())

        # Row 2
        row2 = ttk.Frame(filter_frame)
        row2.pack(fill=tk.X, pady=4)

        ttk.Label(row2, text="Course Code:").pack(side=tk.LEFT, padx=(0, 4))
        courses = sorted(set(e["course_code"] for e in self.entries))
        self.course_var = tk.StringVar(value="All")
        course_cb = ttk.Combobox(row2, textvariable=self.course_var, values=["All"] + courses, width=18)
        course_cb.pack(side=tk.LEFT, padx=(0, 12))
        course_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        course_cb.bind("<KeyRelease>", lambda e: self.apply_filters())

        ttk.Label(row2, text="Lecturer:").pack(side=tk.LEFT, padx=(0, 4))
        lecturers = sorted(set(e["lecturer"] for e in self.entries if e["lecturer"]))
        self.lecturer_var = tk.StringVar(value="All")
        lect_cb = ttk.Combobox(row2, textvariable=self.lecturer_var, values=["All"] + lecturers, width=25)
        lect_cb.pack(side=tk.LEFT, padx=(0, 12))
        lect_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        lect_cb.bind("<KeyRelease>", lambda e: self.apply_filters())

        ttk.Label(row2, text="Search:").pack(side=tk.LEFT, padx=(0, 4))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(row2, textvariable=self.search_var, width=25)
        search_entry.pack(side=tk.LEFT, padx=(0, 8))
        search_entry.bind("<KeyRelease>", lambda e: self.apply_filters())

        ttk.Button(row2, text="Reset Filters", command=self.reset_filters).pack(side=tk.LEFT, padx=4)

        # Action buttons
        action_frame = ttk.Frame(self.root, padding=(10, 4))
        action_frame.pack(fill=tk.X)

        ttk.Button(action_frame, text="Export to Excel", command=self.export_excel).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_frame, text="Export to PDF", command=self.export_pdf).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_frame, text="Open Structured Excel", command=self.open_structured).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_frame, text="Open Original Template", command=self.open_original).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_frame, text="Show Statistics", command=self.show_stats).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_frame, text="About / Help", command=self.show_about).pack(side=tk.RIGHT, padx=4)

        # Treeview (table)
        table_frame = ttk.Frame(self.root, padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("day", "venue", "level", "time", "code", "name", "groups", "lecturer")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")

        headings = {
            "day": ("Day", 90),
            "venue": ("Venue", 160),
            "level": ("Level", 90),
            "time": ("Time Slot", 80),
            "code": ("Course Code", 110),
            "name": ("Course Name", 200),
            "groups": ("Groups", 140),
            "lecturer": ("Lecturer", 180),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text, command=lambda c=col: self.sort_by(c))
            self.tree.column(col, width=width, minwidth=60)

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=4)
        status.pack(fill=tk.X, side=tk.BOTTOM)

        self.sort_column = None
        self.sort_reverse = False

    def apply_filters(self):
        day = self.day_var.get()
        venue = self.venue_var.get()
        level = self.level_var.get()
        course = self.course_var.get().strip()
        lecturer = self.lecturer_var.get().strip()
        search = self.search_var.get().strip().lower()

        self.filtered_entries = []
        for e in self.entries:
            if day != "All" and e["day"] != day:
                continue
            if venue != "All" and e["venue"] != venue:
                continue
            if level != "All" and e["level"] != level:
                continue
            if course and course != "All" and course.lower() not in e["course_code"].lower():
                continue
            if lecturer and lecturer != "All" and lecturer.lower() not in e["lecturer"].lower():
                continue
            if search:
                haystack = " ".join([
                    e["day"], e["venue"], e["level"], e["time_slot"],
                    e["course_code"], e["course_name"], e["groups"], e["lecturer"]
                ]).lower()
                if search not in haystack:
                    continue
            self.filtered_entries.append(e)

        self.refresh_table()
        self.stats_var.set(
            f"Showing {len(self.filtered_entries)} of {len(self.entries)} entries  |  "
            f"Venues: {len(set(e['venue'] for e in self.filtered_entries))}  |  "
            f"Courses: {len(set(e['course_code'] for e in self.filtered_entries))}  |  "
            f"Lecturers: {len(set(e['lecturer'] for e in self.filtered_entries if e['lecturer']))}"
        )
        self.status_var.set(f"Filtered: {len(self.filtered_entries)} records")

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for e in self.filtered_entries:
            self.tree.insert("", tk.END, values=(
                e["day"], e["venue"], e["level"], e["time_slot"],
                e["course_code"], e["course_name"], e["groups"], e["lecturer"]
            ))

    def reset_filters(self):
        self.day_var.set("All")
        self.venue_var.set("All")
        self.level_var.set("All")
        self.course_var.set("All")
        self.lecturer_var.set("All")
        self.search_var.set("")
        self.apply_filters()

    def sort_by(self, col):
        # Map column name to key
        key_map = {
            "day": "day", "venue": "venue", "level": "level", "time": "time_slot",
            "code": "course_code", "name": "course_name", "groups": "groups", "lecturer": "lecturer"
        }
        key = key_map.get(col, col)
        if self.sort_column == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = col
            self.sort_reverse = False
        self.filtered_entries.sort(key=lambda x: (x.get(key) or "").lower(), reverse=self.sort_reverse)
        self.refresh_table()

    def export_excel(self):
        if not openpyxl:
            messagebox.showerror("Missing Library", "openpyxl is required for Excel export.")
            return
        if not self.filtered_entries:
            messagebox.showwarning("No Data", "No entries to export. Adjust filters.")
            return

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        default_name = f"timetable_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        path = filedialog.asksaveasfilename(
            initialdir=str(EXPORTS_DIR),
            initialfile=default_name,
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Timetable Export"

            # Title
            ws.merge_cells("A1:H1")
            ws["A1"] = "Babcock University School of Computing - Teaching Timetable Export"
            ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
            ws["A1"].alignment = Alignment(horizontal="center")

            ws.merge_cells("A2:H2")
            ws["A2"] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Records: {len(self.filtered_entries)}"
            ws["A2"].alignment = Alignment(horizontal="center")

            headers = ["Day", "Venue", "Level", "Time Slot", "Course Code", "Course Name", "Groups", "Lecturer"]
            for col, h in enumerate(headers, 1):
                cell = ws.cell(4, col, h)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="1F4E79")
                cell.alignment = Alignment(horizontal="center", wrap_text=True)

            thin = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin")
            )
            for r, e in enumerate(self.filtered_entries, 5):
                values = [e["day"], e["venue"], e["level"], e["time_slot"],
                          e["course_code"], e["course_name"], e["groups"], e["lecturer"]]
                for c, v in enumerate(values, 1):
                    cell = ws.cell(r, c, v)
                    cell.border = thin
                    cell.alignment = Alignment(wrap_text=True, vertical="top")

            widths = [12, 22, 12, 12, 14, 30, 20, 25]
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = w

            # Also create day sheets if full export (no strong filters)
            if len(self.filtered_entries) > 50:
                by_day = defaultdict(list)
                for e in self.filtered_entries:
                    by_day[e["day"]].append(e)
                for day in DAYS:
                    if day not in by_day:
                        continue
                    ws_d = wb.create_sheet(day[:20])
                    ws_d["A1"] = f"{day} Timetable"
                    ws_d["A1"].font = Font(bold=True, size=12)
                    for col, h in enumerate(headers, 1):
                        cell = ws_d.cell(3, col, h)
                        cell.font = Font(bold=True, color="FFFFFF")
                        cell.fill = PatternFill("solid", fgColor="1F4E79")
                    for r, e in enumerate(by_day[day], 4):
                        values = [e["day"], e["venue"], e["level"], e["time_slot"],
                                  e["course_code"], e["course_name"], e["groups"], e["lecturer"]]
                        for c, v in enumerate(values, 1):
                            ws_d.cell(r, c, v)
                    for i, w in enumerate(widths, 1):
                        ws_d.column_dimensions[get_column_letter(i)].width = w

            wb.save(path)
            self.status_var.set(f"Exported Excel: {path}")
            messagebox.showinfo("Export Successful", f"Excel file saved to:\n{path}")
        except Exception as ex:
            messagebox.showerror("Export Error", str(ex))

    def export_pdf(self):
        if reportlab is None:
            messagebox.showerror("Missing Library", "reportlab is required for PDF export.\nInstall with: pip install reportlab")
            return
        if not self.filtered_entries:
            messagebox.showwarning("No Data", "No entries to export.")
            return

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        default_name = f"timetable_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        path = filedialog.asksaveasfilename(
            initialdir=str(EXPORTS_DIR),
            initialfile=default_name,
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            doc = SimpleDocTemplate(
                path, pagesize=landscape(A4),
                leftMargin=0.5*cm, rightMargin=0.5*cm,
                topMargin=1*cm, bottomMargin=1*cm
            )
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "CustomTitle", parent=styles["Heading1"],
                fontSize=14, textColor=colors.HexColor("#1F4E79"),
                alignment=1, spaceAfter=6
            )
            sub_style = ParagraphStyle(
                "Sub", parent=styles["Normal"],
                fontSize=9, alignment=1, spaceAfter=10
            )
            cell_style = ParagraphStyle(
                "Cell", parent=styles["Normal"],
                fontSize=6, leading=8
            )

            elements = []
            elements.append(Paragraph(
                "Babcock University School of Computing<br/>2026/2027 First Semester Teaching Timetable",
                title_style
            ))
            elements.append(Paragraph(
                f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Records: {len(self.filtered_entries)}",
                sub_style
            ))

            # Limit rows per page for readability
            headers = ["Day", "Venue", "Level", "Time", "Code", "Course Name", "Groups", "Lecturer"]
            data = [headers]

            for e in self.filtered_entries:
                row = [
                    Paragraph(str(e["day"]), cell_style),
                    Paragraph(str(e["venue"])[:20], cell_style),
                    Paragraph(str(e["level"]), cell_style),
                    Paragraph(str(e["time_slot"]), cell_style),
                    Paragraph(str(e["course_code"]), cell_style),
                    Paragraph(str(e["course_name"])[:30], cell_style),
                    Paragraph(str(e["groups"])[:20], cell_style),
                    Paragraph(str(e["lecturer"])[:22], cell_style),
                ]
                data.append(row)

            col_widths = [55, 90, 55, 50, 70, 120, 80, 100]
            table = Table(data, colWidths=col_widths, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 7),
                ("FONTSIZE", (0, 1), (-1, -1), 6),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]))
            elements.append(table)

            doc.build(elements)
            self.status_var.set(f"Exported PDF: {path}")
            messagebox.showinfo("Export Successful", f"PDF file saved to:\n{path}")
        except Exception as ex:
            messagebox.showerror("Export Error", str(ex))

    def open_structured(self):
        path = STRUCTURED_XLSX
        if path.exists():
            try:
                os.startfile(str(path))  # Windows
            except AttributeError:
                import subprocess
                try:
                    subprocess.Popen(["xdg-open", str(path)])
                except Exception:
                    messagebox.showinfo("File Location", f"Structured Excel is at:\n{path}")
        else:
            messagebox.showwarning("Not Found", f"File not found:\n{path}")

    def open_original(self):
        path = ORIGINAL_XLSX
        if path.exists():
            try:
                os.startfile(str(path))
            except AttributeError:
                import subprocess
                try:
                    subprocess.Popen(["xdg-open", str(path)])
                except Exception:
                    messagebox.showinfo("File Location", f"Original template is at:\n{path}")
        else:
            messagebox.showwarning("Not Found", f"File not found:\n{path}")

    def show_stats(self):
        from collections import Counter
        venues = Counter(e["venue"] for e in self.entries)
        courses = Counter(e["course_code"] for e in self.entries)
        lecturers = Counter(e["lecturer"] for e in self.entries if e["lecturer"])
        days = Counter(e["day"] for e in self.entries)

        msg = (
            f"=== Timetable Statistics ===\n\n"
            f"Total Entries: {len(self.entries)}\n"
            f"Unique Venues: {len(venues)}\n"
            f"Unique Courses: {len(courses)}\n"
            f"Unique Lecturers: {len(lecturers)}\n\n"
            f"Entries per Day:\n"
        )
        for d in DAYS:
            msg += f"  {d}: {days.get(d, 0)}\n"
        msg += "\nTop 5 Venues by usage:\n"
        for v, c in venues.most_common(5):
            msg += f"  {v}: {c}\n"
        msg += "\nTop 5 Courses:\n"
        for c, n in courses.most_common(5):
            msg += f"  {c}: {n}\n"

        messagebox.showinfo("Statistics", msg)

    def show_about(self):
        msg = (
            "Babcock University Course-Venue-Lecturers Timetable System\n\n"
            "Designed and implemented based on the official\n"
            "School of Computing 2026/2027 First Semester Teaching Timetable.\n\n"
            "Features:\n"
            "• Browse and filter by Day, Venue, Level, Course, Lecturer\n"
            "• Full-text search across all fields\n"
            "• Export current view to Excel (.xlsx) and PDF\n"
            "• Access original and structured timetable files\n"
            "• Statistics overview\n\n"
            "This system fulfills the assignment requirement to design and\n"
            "implement a Course-Venue-Lecturers Timetable System using the\n"
            "Babcock University timetable scheduling template, with GUI and\n"
            "export capabilities to Excel and PDF formats.\n\n"
            "Data source: School of Computing 2026/2027 First Semester\n"
            "Teaching Timetable v0.31"
        )
        messagebox.showinfo("About", msg)


def main():
    root = tk.Tk()
    app = TimetableApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
