import javax.swing.*;
import javax.swing.border.*;
import javax.swing.table.*;
import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.util.List;

public class TimetableApp extends JFrame {

    private TimetableData data = new TimetableData();
    private JTable table;
    private DefaultTableModel tableModel;
    private JComboBox<String> dayCombo, venueCombo, levelCombo, courseCombo, lecturerCombo;
    private JTextField searchField;
    private JLabel statusLabel, statsLabel;

    private static final String[] COLUMN_NAMES = {
        "Day", "Venue", "Level", "Time Slot", "Course Code", "Course Name", "Groups", "Lecturer"
    };

    public TimetableApp() {
        setTitle("Babcock University - Course-Venue-Lecturers Timetable System");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(1200, 750);
        setLocationRelativeTo(null);
        setMinimumSize(new Dimension(900, 550));

        String csvPath = findDataFile();
        try {
            data.loadFromCSV(csvPath);
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this,
                "Could not load data file:\n" + csvPath + "\n\n" + ex.getMessage() +
                "\n\nMake sure timetable_data.csv is in the data folder.",
                "Data Load Error", JOptionPane.ERROR_MESSAGE);
        }

        buildUI();
        applyFilters();
    }

    private String findDataFile() {
        String[] candidates = {
            "data/timetable_data.csv",
            "../data/timetable_data.csv",
            "java/data/timetable_data.csv",
            "TimetableSystem/java/data/timetable_data.csv"
        };
        for (String p : candidates) {
            File f = new File(p);
            if (f.exists()) return f.getAbsolutePath();
        }

        try {
            String base = new File(TimetableApp.class.getProtectionDomain()
                    .getCodeSource().getLocation().toURI()).getParent();
            File f = new File(base, "data/timetable_data.csv");
            if (f.exists()) return f.getAbsolutePath();
            f = new File(base, "../data/timetable_data.csv");
            if (f.exists()) return f.getAbsolutePath();
        } catch (Exception ignored) {}
        return "data/timetable_data.csv";
    }

    private void buildUI() {
        JPanel titlePanel = new JPanel(new BorderLayout());
        titlePanel.setBackground(new Color(31, 78, 121));
        titlePanel.setBorder(new EmptyBorder(12, 15, 12, 15));

        JLabel title = new JLabel("<html><center>BABCOCK UNIVERSITY<br>" +
                "<span style='font-size:12px'>School of Computing - 2026/2027 First Semester Teaching Timetable</span></center></html>");
        title.setForeground(Color.WHITE);
        title.setFont(new Font("Segoe UI", Font.BOLD, 16));
        title.setHorizontalAlignment(SwingConstants.CENTER);
        titlePanel.add(title, BorderLayout.CENTER);

        statsLabel = new JLabel(" ");
        statsLabel.setForeground(new Color(200, 220, 255));
        statsLabel.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        statsLabel.setHorizontalAlignment(SwingConstants.CENTER);
        titlePanel.add(statsLabel, BorderLayout.SOUTH);

        JPanel filterPanel = new JPanel(new GridBagLayout());
        filterPanel.setBorder(BorderFactory.createTitledBorder(
                BorderFactory.createLineBorder(new Color(31, 78, 121), 1),
                " Filters & Search ",
                TitledBorder.LEFT, TitledBorder.TOP,
                new Font("Segoe UI", Font.BOLD, 12), new Color(31, 78, 121)));
        filterPanel.setBackground(new Color(245, 248, 252));
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(4, 6, 4, 6);
        gbc.fill = GridBagConstraints.HORIZONTAL;

        gbc.gridy = 0;
        gbc.gridx = 0; filterPanel.add(new JLabel("Day:"), gbc);
        dayCombo = new JComboBox<>();
        dayCombo.addItem("All");
        for (String d : data.getUniqueValues("day")) dayCombo.addItem(d);
        gbc.gridx = 1; filterPanel.add(dayCombo, gbc);

        gbc.gridx = 2; filterPanel.add(new JLabel("Venue:"), gbc);
        venueCombo = new JComboBox<>();
        venueCombo.addItem("All");
        for (String v : data.getUniqueValues("venue")) venueCombo.addItem(v);
        gbc.gridx = 3; gbc.weightx = 0.3; filterPanel.add(venueCombo, gbc);
        gbc.weightx = 0;

        gbc.gridx = 4; filterPanel.add(new JLabel("Level:"), gbc);
        levelCombo = new JComboBox<>();
        levelCombo.addItem("All");
        for (String l : data.getUniqueValues("level")) levelCombo.addItem(l);
        gbc.gridx = 5; filterPanel.add(levelCombo, gbc);

        gbc.gridy = 1;
        gbc.gridx = 0; filterPanel.add(new JLabel("Course:"), gbc);
        courseCombo = new JComboBox<>();
        courseCombo.addItem("All");
        for (String c : data.getUniqueValues("coursecode")) courseCombo.addItem(c);
        courseCombo.setEditable(true);
        gbc.gridx = 1; filterPanel.add(courseCombo, gbc);

        gbc.gridx = 2; filterPanel.add(new JLabel("Lecturer:"), gbc);
        lecturerCombo = new JComboBox<>();
        lecturerCombo.addItem("All");
        for (String l : data.getUniqueValues("lecturer")) lecturerCombo.addItem(l);
        lecturerCombo.setEditable(true);
        gbc.gridx = 3; filterPanel.add(lecturerCombo, gbc);

        gbc.gridx = 4; filterPanel.add(new JLabel("Search:"), gbc);
        searchField = new JTextField(15);
        gbc.gridx = 5; filterPanel.add(searchField, gbc);

        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 4));
        btnRow.setBackground(new Color(245, 248, 252));
        JButton applyBtn = createButton("Apply Filters", new Color(31, 78, 121));
        JButton resetBtn = createButton("Reset", new Color(100, 100, 100));
        JButton exportBtn = createButton("Export to Excel (CSV)", new Color(0, 120, 60));
        JButton statsBtn = createButton("Statistics", new Color(80, 60, 140));
        JButton aboutBtn = createButton("About", new Color(70, 70, 70));

        applyBtn.addActionListener(e -> applyFilters());
        resetBtn.addActionListener(e -> resetFilters());
        exportBtn.addActionListener(e -> exportToCSV());
        statsBtn.addActionListener(e -> showStatistics());
        aboutBtn.addActionListener(e -> showAbout());

        ActionListener live = e -> applyFilters();
        dayCombo.addActionListener(live);
        venueCombo.addActionListener(live);
        levelCombo.addActionListener(live);
        courseCombo.addActionListener(live);
        lecturerCombo.addActionListener(live);
        searchField.addKeyListener(new KeyAdapter() {
            @Override public void keyReleased(KeyEvent e) { applyFilters(); }
        });

        btnRow.add(applyBtn);
        btnRow.add(resetBtn);
        btnRow.add(exportBtn);
        btnRow.add(statsBtn);
        btnRow.add(aboutBtn);

        tableModel = new DefaultTableModel(COLUMN_NAMES, 0) {
            @Override public boolean isCellEditable(int row, int column) { return false; }
        };
        table = new JTable(tableModel);
        table.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        table.setRowHeight(22);
        table.setAutoCreateRowSorter(true);
        table.setSelectionMode(ListSelectionModel.MULTIPLE_INTERVAL_SELECTION);
        table.setFillsViewportHeight(true);
        table.setShowGrid(true);
        table.setGridColor(new Color(220, 220, 220));

        JTableHeader header = table.getTableHeader();
        header.setFont(new Font("Segoe UI", Font.BOLD, 12));
        header.setBackground(new Color(31, 78, 121));
        header.setForeground(Color.WHITE);
        header.setPreferredSize(new Dimension(header.getWidth(), 28));

        int[] widths = {80, 150, 80, 80, 100, 200, 130, 160};
        for (int i = 0; i < widths.length; i++) {
            table.getColumnModel().getColumn(i).setPreferredWidth(widths[i]);
        }

        JScrollPane scrollPane = new JScrollPane(table);
        scrollPane.setBorder(BorderFactory.createLineBorder(new Color(200, 200, 200)));

        statusLabel = new JLabel(" Ready");
        statusLabel.setFont(new Font("Segoe UI", Font.PLAIN, 11));
        statusLabel.setBorder(new EmptyBorder(4, 10, 4, 10));
        statusLabel.setOpaque(true);
        statusLabel.setBackground(new Color(240, 240, 240));

        JPanel centerPanel = new JPanel(new BorderLayout(0, 6));
        centerPanel.setBorder(new EmptyBorder(8, 10, 4, 10));
        centerPanel.add(filterPanel, BorderLayout.NORTH);
        centerPanel.add(btnRow, BorderLayout.CENTER);

        JPanel main = new JPanel(new BorderLayout());
        main.add(titlePanel, BorderLayout.NORTH);
        main.add(centerPanel, BorderLayout.NORTH);   // will be adjusted

        getContentPane().setLayout(new BorderLayout());
        getContentPane().add(titlePanel, BorderLayout.NORTH);

        JPanel mid = new JPanel(new BorderLayout(0, 5));
        mid.setBorder(new EmptyBorder(6, 10, 0, 10));
        mid.add(filterPanel, BorderLayout.NORTH);
        mid.add(btnRow, BorderLayout.CENTER);
        mid.add(scrollPane, BorderLayout.SOUTH); // temporary

        JPanel content = new JPanel(new BorderLayout(0, 6));
        content.setBorder(new EmptyBorder(8, 10, 4, 10));
        content.add(filterPanel, BorderLayout.NORTH);

        JPanel southOfFilter = new JPanel(new BorderLayout());
        southOfFilter.add(btnRow, BorderLayout.NORTH);
        southOfFilter.add(scrollPane, BorderLayout.CENTER);
        content.add(southOfFilter, BorderLayout.CENTER);

        getContentPane().add(content, BorderLayout.CENTER);
        getContentPane().add(statusLabel, BorderLayout.SOUTH);
    }

    private JButton createButton(String text, Color bg) {
        JButton btn = new JButton(text);
        btn.setFont(new Font("Segoe UI", Font.BOLD, 12));
        btn.setBackground(bg);
        btn.setForeground(Color.WHITE);
        btn.setFocusPainted(false);
        btn.setBorder(new EmptyBorder(6, 14, 6, 14));
        btn.setCursor(new Cursor(Cursor.HAND_CURSOR));
        return btn;
    }

    private void applyFilters() {
        String day = (String) dayCombo.getSelectedItem();
        String venue = (String) venueCombo.getSelectedItem();
        String level = (String) levelCombo.getSelectedItem();
        String course = courseCombo.getSelectedItem() != null ? courseCombo.getSelectedItem().toString() : "All";
        String lecturer = lecturerCombo.getSelectedItem() != null ? lecturerCombo.getSelectedItem().toString() : "All";
        String search = searchField.getText();

        List<TimetableEntry> filtered = data.filter(day, venue, level, course, lecturer, search);

        tableModel.setRowCount(0);
        for (TimetableEntry e : filtered) {
            tableModel.addRow(new Object[]{
                e.getDay(), e.getVenue(), e.getLevel(), e.getTimeSlot(),
                e.getCourseCode(), e.getCourseName(), e.getGroups(), e.getLecturer()
            });
        }

        int total = data.size();
        int shown = filtered.size();
        statsLabel.setText("Showing " + shown + " of " + total + " entries");
        statusLabel.setText(" Filtered: " + shown + " records  |  Double-click a column header to sort");
    }

    private void resetFilters() {
        dayCombo.setSelectedItem("All");
        venueCombo.setSelectedItem("All");
        levelCombo.setSelectedItem("All");
        courseCombo.setSelectedItem("All");
        lecturerCombo.setSelectedItem("All");
        searchField.setText("");
        applyFilters();
    }

    private void exportToCSV() {
        if (tableModel.getRowCount() == 0) {
            JOptionPane.showMessageDialog(this, "No data to export. Adjust filters.",
                    "Export", JOptionPane.WARNING_MESSAGE);
            return;
        }

        JFileChooser chooser = new JFileChooser();
        chooser.setDialogTitle("Export Timetable to Excel-compatible CSV");
        chooser.setSelectedFile(new File("Babcock_Timetable_Export.csv"));
        chooser.setFileFilter(new javax.swing.filechooser.FileNameExtensionFilter("CSV files (*.csv)", "csv"));

        if (chooser.showSaveDialog(this) != JFileChooser.APPROVE_OPTION) return;

        File file = chooser.getSelectedFile();
        if (!file.getName().toLowerCase().endsWith(".csv")) {
            file = new File(file.getAbsolutePath() + ".csv");
        }

        try (PrintWriter pw = new PrintWriter(new FileWriter(file))) {
            // Header
            pw.println("Day,Venue,Level,Time Slot,Course Code,Course Name,Groups,Lecturer");

            for (int r = 0; r < tableModel.getRowCount(); r++) {
                StringBuilder sb = new StringBuilder();
                for (int c = 0; c < tableModel.getColumnCount(); c++) {
                    if (c > 0) sb.append(',');
                    Object val = tableModel.getValueAt(r, c);
                    String s = (val == null) ? "" : val.toString();
                    // Escape if needed
                    if (s.contains(",") || s.contains("\"") || s.contains("\n")) {
                        s = "\"" + s.replace("\"", "\"\"") + "\"";
                    }
                    sb.append(s);
                }
                pw.println(sb.toString());
            }
            statusLabel.setText(" Exported " + tableModel.getRowCount() + " rows to: " + file.getAbsolutePath());
            JOptionPane.showMessageDialog(this,
                    "Successfully exported " + tableModel.getRowCount() + " records to:\n" + file.getAbsolutePath() +
                    "\n\nOpen this file with Microsoft Excel or LibreOffice Calc.",
                    "Export Successful", JOptionPane.INFORMATION_MESSAGE);
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this, "Export failed:\n" + ex.getMessage(),
                    "Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void showStatistics() {
        List<TimetableEntry> all = data.getAllEntries();
        java.util.Map<String, Integer> dayCount = new java.util.TreeMap<>();
        java.util.Map<String, Integer> venueCount = new java.util.HashMap<>();
        java.util.Set<String> courses = new java.util.HashSet<>();
        java.util.Set<String> lecturers = new java.util.HashSet<>();

        for (TimetableEntry e : all) {
            dayCount.merge(e.getDay(), 1, Integer::sum);
            venueCount.merge(e.getVenue(), 1, Integer::sum);
            courses.add(e.getCourseCode());
            if (!e.getLecturer().isEmpty()) lecturers.add(e.getLecturer());
        }

        StringBuilder sb = new StringBuilder();
        sb.append("=== BABCOCK UNIVERSITY TIMETABLE STATISTICS ===\n\n");
        sb.append("Total Entries     : ").append(all.size()).append("\n");
        sb.append("Unique Venues     : ").append(venueCount.size()).append("\n");
        sb.append("Unique Courses    : ").append(courses.size()).append("\n");
        sb.append("Unique Lecturers  : ").append(lecturers.size()).append("\n\n");
        sb.append("--- Entries per Day ---\n");
        for (String d : new String[]{"Monday","Tuesday","Wednesday","Thursday","Friday"}) {
            sb.append(String.format("  %-12s : %d\n", d, dayCount.getOrDefault(d, 0)));
        }
        sb.append("\n--- Top 8 Venues ---\n");
        venueCount.entrySet().stream()
                .sorted((a, b) -> b.getValue().compareTo(a.getValue()))
                .limit(8)
                .forEach(e -> sb.append(String.format("  %-25s : %d\n", e.getKey(), e.getValue())));

        JTextArea area = new JTextArea(sb.toString());
        area.setFont(new Font("Consolas", Font.PLAIN, 13));
        area.setEditable(false);
        JScrollPane sp = new JScrollPane(area);
        sp.setPreferredSize(new Dimension(420, 380));
        JOptionPane.showMessageDialog(this, sp, "Timetable Statistics", JOptionPane.INFORMATION_MESSAGE);
    }

    private void showAbout() {
        String msg = "<html><body style='width:380px; font-family:Segoe UI; font-size:12px'>"
                + "<h2 style='color:#1F4E79'>Course-Venue-Lecturers Timetable System</h2>"
                + "<b>Babcock University - School of Computing</b><br>"
                + "2026/2027 First Semester Teaching Timetable<br><br>"
                + "<b>Features:</b><ul>"
                + "<li>Browse full official timetable (459 entries)</li>"
                + "<li>Filter by Day, Venue, Level, Course, Lecturer</li>"
                + "<li>Live search across all fields</li>"
                + "<li>Sortable columns</li>"
                + "<li>Export filtered view to Excel-compatible CSV</li>"
                + "<li>Statistics dashboard</li>"
                + "</ul>"
                + "<b>Technical:</b> Pure Java Swing - no external libraries.<br>"
                + "Compiles and runs with standard JDK (javac / java).<br><br>"
                + "Data source: Official School of Computing<br>"
                + "2026/2027 First Semester Teaching Timetable v0.31<br><br>"
                + "<i>Assignment: Design and implement a Course-Venue-Lecturers<br>"
                + "Timetable System using the Babcock University template,<br>"
                + "with GUI and export to Excel format.</i>"
                + "</body></html>";
        JOptionPane.showMessageDialog(this, msg, "About", JOptionPane.INFORMATION_MESSAGE);
    }

    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {}

        SwingUtilities.invokeLater(() -> {
            TimetableApp app = new TimetableApp();
            app.setVisible(true);
        });
    }
}
