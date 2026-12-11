import csv
from datetime import datetime
import os


def mark_attendance(name):
    file_name = "attendance.csv"

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%I:%M:%S %p")

    # Create file if it doesn't exist
    if not os.path.exists(file_name):
        with open(file_name, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Name", "Date", "Time"])

    # Check if attendance already exists
    with open(file_name, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)

        for row in reader:
            if len(row) < 2:
                continue

            if row[0].strip() == name and row[1].strip() == today:
                return False      # Already marked today

    # Add new attendance
    with open(file_name, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([name, today, current_time])

    return True                  # Attendance marked successfully