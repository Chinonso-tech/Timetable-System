import java.io.*;
import java.util.*;

public class TimetableData {
    private List<TimetableEntry> entries = new ArrayList<>();

    public void loadFromCSV(String filePath) throws IOException {
        entries.clear();
        try (BufferedReader br = new BufferedReader(new FileReader(filePath))) {
            String line = br.readLine(); // skip header
            if (line == null) return;

            while ((line = br.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                String[] parts = parseCSVLine(line);
                if (parts.length >= 8) {
                    TimetableEntry e = new TimetableEntry(
                        parts[0], parts[1], parts[2], parts[3],
                        parts[4], parts[5], parts[6], parts[7]
                    );
                    entries.add(e);
                }
            }
        }
    }

    private String[] parseCSVLine(String line) {
        List<String> result = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;

        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == '"') {
                inQuotes = !inQuotes;
            } else if (c == ',' && !inQuotes) {
                result.add(current.toString());
                current = new StringBuilder();
            } else {
                current.append(c);
            }
        }
        result.add(current.toString());
        return result.toArray(new String[0]);
    }

    public List<TimetableEntry> getAllEntries() {
        return Collections.unmodifiableList(entries);
    }

    public int size() {
        return entries.size();
    }

    public List<String> getUniqueValues(String field) {
        Set<String> set = new TreeSet<>();
        for (TimetableEntry e : entries) {
            String val = "";
            switch (field.toLowerCase()) {
                case "day": val = e.getDay(); break;
                case "venue": val = e.getVenue(); break;
                case "level": val = e.getLevel(); break;
                case "coursecode": val = e.getCourseCode(); break;
                case "lecturer": val = e.getLecturer(); break;
            }
            if (val != null && !val.isEmpty()) set.add(val);
        }
        return new ArrayList<>(set);
    }

    public List<TimetableEntry> filter(String day, String venue, String level, String courseCode, String lecturer, String searchText) {
        List<TimetableEntry> result = new ArrayList<>();
        String search = (searchText == null) ? "" : searchText.trim().toLowerCase();

        for (TimetableEntry e : entries) {
            if (day != null && !day.isEmpty() && !day.equalsIgnoreCase("All")
                    && !e.getDay().equalsIgnoreCase(day)) continue;

            if (venue != null && !venue.isEmpty() && !venue.equalsIgnoreCase("All")
                    && !e.getVenue().equalsIgnoreCase(venue)) continue;

            if (level != null && !level.isEmpty() && !level.equalsIgnoreCase("All")
                    && !e.getLevel().equalsIgnoreCase(level)) continue;

            if (courseCode != null && !courseCode.isEmpty() && !courseCode.equalsIgnoreCase("All")
                    && !e.getCourseCode().toLowerCase().contains(courseCode.toLowerCase())) continue;

            if (lecturer != null && !lecturer.isEmpty() && !lecturer.equalsIgnoreCase("All")
                    && !e.getLecturer().toLowerCase().contains(lecturer.toLowerCase())) continue;

            if (!search.isEmpty() && !e.toSearchString().contains(search)) continue;

            result.add(e);
        }
        return result;
    }
}
