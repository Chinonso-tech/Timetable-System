public class TimetableEntry {
    private String day;
    private String venue;
    private String level;
    private String timeSlot;
    private String courseCode;
    private String courseName;
    private String groups;
    private String lecturer;

    public TimetableEntry(String day, String venue, String level, String timeSlot, String courseCode, String courseName, String groups, String lecturer) {
        this.day = day != null ? day.trim() : "";
        this.venue = venue != null ? venue.trim() : "";
        this.level = level != null ? level.trim() : "";
        this.timeSlot = timeSlot != null ? timeSlot.trim() : "";
        this.courseCode = courseCode != null ? courseCode.trim() : "";
        this.courseName = courseName != null ? courseName.trim() : "";
        this.groups = groups != null ? groups.trim() : "";
        this.lecturer = lecturer != null ? lecturer.trim() : "";
    }

    public String getDay() { return day; }
    public String getVenue() { return venue; }
    public String getLevel() { return level; }
    public String getTimeSlot() { return timeSlot; }
    public String getCourseCode() { return courseCode; }
    public String getCourseName() { return courseName; }
    public String getGroups() { return groups; }
    public String getLecturer() { return lecturer; }

    public String toSearchString() {
        return (day + " " + venue + " " + level + " " + timeSlot + " " +
                courseCode + " " + courseName + " " + groups + " " + lecturer).toLowerCase();
    }

    @Override
    public String toString() {
        return courseCode + " | " + day + " " + timeSlot + " @ " + venue + " (" + lecturer + ")";
    }
}
