from pathlib import Path
from time import monotonic
from uuid import uuid4

import cv2
import face_recognition as fr

IMAGE_PATH = Path(__file__).resolve().parents[2] / "Images"
IMAGE_PATH.mkdir(exist_ok=True)


def capture_face(name: str):
    """Capture one face using this computer's webcam. S saves; Q cancels."""
    # Unique filenames allow two employees to have the same name.
    filename = IMAGE_PATH / f"{uuid4().hex}.jpg"
    cap = cv2.VideoCapture(0)

    try:
        if not cap.isOpened():
            return False, "Unable to open camera. Close other camera windows first."

        started = monotonic()
        message = "Press S to Save | Q to Cancel"
        while monotonic() - started < 120:
            success, frame = cap.read()
            if not success:
                return False, "Unable to read camera."

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            faces = fr.face_locations(rgb)

            # Draw on a copy so the saved reference photo stays clean.
            preview = frame.copy()
            for top, right, bottom, left in faces:
                cv2.rectangle(preview, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(preview, message, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                        0.65, (0, 255, 0), 2)
            cv2.imshow("Register Face", preview)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                return False, "Registration cancelled."
            if key == ord("s"):
                if len(faces) != 1:
                    message = "Show exactly one face, then press S"
                    continue
                if not cv2.imwrite(str(filename), frame):
                    return False, "Could not save the photo. Please try again."
                return True, f"Images/{filename.name}"

        return False, "Camera timed out. Please start registration again."
    except cv2.error:
        return False, "Camera error. Close other camera windows and try again."
    finally:
        cap.release()
        cv2.destroyAllWindows()
