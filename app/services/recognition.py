"""Use the same face matching steps for the browser and webcam script."""
import base64
import binascii

import cv2
import face_recognition as fr
import numpy as np

from attendence import find_employee, load_known_faces


def recognize_employee(image_text, employees):
    try:
        image_bytes = base64.b64decode(image_text, validate=True)
        frame = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    except (binascii.Error, ValueError, cv2.error):
        raise ValueError("The camera image could not be read. Please try again.")
    if frame is None:
        raise ValueError("The camera image could not be read. Please try again.")

    # Keep recognition fast enough for a normal laptop.
    height, width = frame.shape[:2]
    if max(height, width) > 640:
        scale = 640 / max(height, width)
        frame = cv2.resize(frame, (round(width * scale), round(height * scale)))
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    locations = fr.face_locations(rgb)
    if len(locations) != 1:
        raise ValueError("Show exactly one face in the camera, then try again.")
    encodings = fr.face_encodings(rgb, locations)
    if not encodings:
        raise ValueError("Your face is not clear enough. Face the camera and try again.")

    known_faces, known_employees = load_known_faces(employees)
    if not known_faces:
        raise ValueError("No registered face photos are available. Add an employee first.")
    employee = find_employee(encodings[0], known_faces, known_employees)
    if employee is None:
        raise ValueError("Face not recognized. Use a registered face and good lighting.")
    return employee
