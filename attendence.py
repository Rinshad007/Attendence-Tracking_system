"""Recognize registered faces and mark attendance. Press Q to stop."""
import argparse
from datetime import date
from pathlib import Path
import time

import cv2
import face_recognition as fr
import numpy as np
import requests

API_URL = "http://127.0.0.1:8000"
IMAGE_DIR = Path(__file__).resolve().parent / "Images"
MATCH_TOLERANCE = 0.55  # Smaller values require a closer face match.


def load_known_faces(employees):
    """Convert each employee photo into a face encoding (a list of numbers)."""
    known_faces = []
    known_employees = []
    for employee in employees:
        image_path = employee.get("image_path")
        if not image_path:
            print(f"Skipping {employee['name']}: no registered photo.")
            continue
        filename = Path(image_path.replace("\\", "/")).name
        photo = cv2.imread(str(IMAGE_DIR / filename))
        if photo is None:
            print(f"Skipping {employee['name']}: photo could not be read.")
            continue

        rgb = cv2.cvtColor(photo, cv2.COLOR_BGR2RGB)
        locations = fr.face_locations(rgb)
        if len(locations) != 1:
            print(f"Skipping {employee['name']}: photo must contain exactly one face.")
            continue
        encodings = fr.face_encodings(rgb, locations)
        if encodings:
            known_faces.append(encodings[0])
            # Keep the database ID with the encoding, even if names are equal.
            known_employees.append(employee)
    return known_faces, known_employees


def find_employee(encoding, known_faces, employees):
    """Choose the closest registered face, only if it is close enough."""
    if not known_faces:
        return None
    distances = fr.face_distance(known_faces, encoding)
    best_match = int(np.argmin(distances))
    if distances[best_match] <= MATCH_TOLERANCE:
        return employees[best_match]
    return None


def mark_attendance(employee_id, action):
    """Ask the API to save check-in or check-out; return success and a message."""
    try:
        response = requests.post(
            f"{API_URL}/attendance/{action}",
            json={"employee_id": employee_id}, timeout=5,
        )
        if response.status_code == 200:
            return True, "Checked in" if action == "check-in" else "Checked out"
        message = response.json().get("detail", "Attendance could not be saved")
        already_done = message in (
            "Attendance already marked today", "Employee has already checked out"
        )
        return already_done, str(message)
    except (requests.RequestException, ValueError):
        return False, "Cannot reach the API. Check that the backend is running."


def main(action="check-in"):
    try:
        response = requests.get(f"{API_URL}/employees/", timeout=5)
        response.raise_for_status()
        known_faces, employees = load_known_faces(response.json())
    except (requests.RequestException, ValueError) as error:
        print("Could not load employees. Start the backend first:", error)
        return

    if not known_faces:
        print("No usable faces found. Register an employee on the Employees page first.")
        return

    # Speech is optional: recognition still works if audio is unavailable.
    try:
        from speech import speak
    except Exception:
        speak = print

    print(f"Loaded {len(known_faces)} faces. Mode: {action}. Press Q to stop.")
    print("After registering more employees, restart this script to load their photos.")
    camera = cv2.VideoCapture(0)
    completed = {}
    last_attempt = {}
    current_day = date.today()
    try:
        if not camera.isOpened():
            print("Unable to open camera. Close the registration window first.")
            return
        while True:
            success, frame = camera.read()
            if not success:
                print("Unable to read camera.")
                break
            if date.today() != current_day:
                completed.clear()
                last_attempt.clear()
                current_day = date.today()

            # A smaller frame makes face detection faster on a normal laptop.
            small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            locations = fr.face_locations(rgb)
            encodings = fr.face_encodings(rgb, locations)

            for encoding, (top, right, bottom, left) in zip(encodings, locations):
                employee = find_employee(encoding, known_faces, employees)
                message, color = "Unknown face", (0, 0, 255)
                if employee is not None:
                    employee_id = employee["id"]
                    message, color = employee["name"], (0, 255, 0)
                    now = time.monotonic()
                    if employee_id in completed:
                        message = f"{employee['name']}: {completed[employee_id]}"
                    elif now - last_attempt.get(employee_id, float("-inf")) >= 5:
                        last_attempt[employee_id] = now
                        saved, result = mark_attendance(employee_id, action)
                        message = f"{employee['name']}: {result}"
                        print(message)
                        if saved:
                            completed[employee_id] = result
                            speak(message)
                        else:
                            color = (0, 165, 255)

                # Scale the detected face position back to the original frame.
                top, right, bottom, left = top * 4, right * 4, bottom * 4, left * 4
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, message, (left, max(25, top - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            cv2.imshow(f"Attendance - {action} | Q to stop", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-out", action="store_true", help="Mark check-out instead of check-in")
    args = parser.parse_args()
    main("check-out" if args.check_out else "check-in")
