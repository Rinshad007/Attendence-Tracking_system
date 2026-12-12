"""Small regression checks; no real camera or PostgreSQL connection is used."""
import os
import base64
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import numpy as np
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import event

import attendence
from app.api.employees import delete_employee
from app.crud import attendance, employee
from app.db.database import Base, engine, SessionLocal
from app.schemas.employee import EmployeeCreate
from app.schemas.face import FaceRegisterRequest
from app.services import face_service
from app.services.recognition import recognize_employee
from app.api.attendance import scan_attendance
from app.schemas.attendance import FaceAttendanceRequest


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, _):
    connection.execute("PRAGMA foreign_keys=ON")


class AttendanceTests(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(engine)
        self.db = SessionLocal()
        self.person = employee.create_employee(self.db, EmployeeCreate(name="Learner"))

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(engine)

    def test_check_in_and_out_only_once_per_day(self):
        record, _ = attendance.check_in_employee(self.db, self.person.id)
        self.assertIsNotNone(record)
        duplicate, _ = attendance.check_in_employee(self.db, self.person.id)
        self.assertIsNone(duplicate)
        record, _ = attendance.check_out_employee(self.db, self.person.id)
        self.assertIsNotNone(record.check_out)
        duplicate, _ = attendance.check_out_employee(self.db, self.person.id)
        self.assertIsNone(duplicate)

    def test_checkout_requires_checkin(self):
        record, message = attendance.check_out_employee(self.db, self.person.id)
        self.assertIsNone(record)
        self.assertEqual(message, "Employee has not checked in today")

    def test_unknown_id_cannot_check_in(self):
        record, message = attendance.check_in_employee(self.db, 9999)
        self.assertIsNone(record)
        self.assertEqual(message, "Employee not found")

    def test_delete_preserves_attendance_history(self):
        attendance.check_in_employee(self.db, self.person.id)
        with self.assertRaises(HTTPException) as error:
            delete_employee(self.person.id, self.db)
        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(len(attendance.get_all_attendance(self.db)), 1)
        self.assertIsNotNone(employee.get_employee(self.db, self.person.id))

    def test_registration_rejects_blank_name(self):
        with self.assertRaises(ValidationError):
            FaceRegisterRequest(name="   ")
        self.assertEqual(FaceRegisterRequest(name=" Learner ").name, "Learner")

    def test_browser_scan_saves_matched_employee_and_rejects_duplicate(self):
        person = {"id": self.person.id, "name": self.person.name}
        with patch("app.api.attendance.recognize_employee", return_value=person):
            result = scan_attendance(FaceAttendanceRequest(image="test"), self.db)
            self.assertEqual(result["attendance"].employee_id, self.person.id)
            with self.assertRaises(HTTPException) as error:
                scan_attendance(FaceAttendanceRequest(image="test"), self.db)
            self.assertEqual(error.exception.status_code, 409)
            result = scan_attendance(FaceAttendanceRequest(image="test", action="check-out"), self.db)
            self.assertIsNotNone(result["attendance"].check_out)
        self.assertEqual(len(attendance.get_all_attendance(self.db)), 1)

    def test_unknown_browser_face_does_not_save_attendance(self):
        with patch("app.api.attendance.recognize_employee", side_effect=ValueError("Face not recognized")):
            with self.assertRaises(HTTPException) as error:
                scan_attendance(FaceAttendanceRequest(image="test"), self.db)
        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(attendance.get_all_attendance(self.db), [])


class FaceTests(unittest.TestCase):
    def setUp(self):
        self.frame = np.zeros((100, 100, 3), dtype=np.uint8)
        self.camera = MagicMock()
        self.camera.isOpened.return_value = True
        self.camera.read.return_value = (True, self.frame)
        self.mock(face_service.cv2, "VideoCapture", return_value=self.camera)
        self.mock(face_service.cv2, "imshow")
        self.mock(face_service.cv2, "destroyAllWindows")
        self.keys = self.mock(face_service.cv2, "waitKey", return_value=ord("s"))
        self.write = self.mock(face_service.cv2, "imwrite", return_value=True)
        self.locations = self.mock(face_service.fr, "face_locations", return_value=[(10, 60, 60, 10)])

    def mock(self, target, name, **kwargs):
        patcher = patch.object(target, name, **kwargs)
        result = patcher.start()
        self.addCleanup(patcher.stop)
        return result

    def test_photo_path_is_unique_and_inside_images(self):
        saved, first_path = face_service.capture_face("../Same Name")
        _, second_path = face_service.capture_face("../Same Name")
        self.assertTrue(saved)
        self.assertNotEqual(first_path, second_path)
        self.assertEqual(Path(self.write.call_args.args[0]).parent, face_service.IMAGE_PATH)
        # Preview drawings must not be burned into the reference photo.
        np.testing.assert_array_equal(self.write.call_args.args[1], np.zeros_like(self.frame))
        self.camera.release.assert_called()

    def test_failed_photo_write_is_not_success(self):
        self.write.return_value = False
        saved, message = face_service.capture_face("Learner")
        self.assertFalse(saved)
        self.assertIn("Could not save", message)
        self.camera.release.assert_called_once()

    def test_no_face_and_multiple_faces_are_not_saved(self):
        for locations in ([], [(1, 2, 3, 4), (5, 6, 7, 8)]):
            with self.subTest(locations=locations):
                self.locations.return_value = locations
                self.keys.side_effect = [ord("s"), ord("q")]
                saved, _ = face_service.capture_face("Learner")
                self.assertFalse(saved)
        self.write.assert_not_called()

    def test_same_names_keep_their_own_employee_ids(self):
        people = [
            {"id": 1, "name": "Same", "image_path": "Images/one.jpg"},
            {"id": 2, "name": "Same", "image_path": "Images/two.jpg"},
        ]
        self.mock(attendence.cv2, "imread", return_value=self.frame)
        self.mock(attendence.fr, "face_encodings", side_effect=[[np.zeros(128)], [np.ones(128)]])
        faces, loaded = attendence.load_known_faces(people)
        self.assertEqual(attendence.find_employee(np.ones(128), faces, loaded)["id"], 2)
        self.assertIsNone(attendence.find_employee(np.full(128, 10), faces, loaded))
        self.assertIsNone(attendence.find_employee(np.ones(128), [], []))

    def test_checkout_conflict_does_not_mark_person_completed(self):
        response = MagicMock(status_code=409)
        response.json.return_value = {"detail": "Employee has not checked in today"}
        with patch.object(attendence.requests, "post", return_value=response) as post:
            saved, _ = attendence.mark_attendance(2, "check-out")
        self.assertFalse(saved)
        self.assertEqual(post.call_args.kwargs["json"], {"employee_id": 2})

    def test_browser_recognition_uses_registered_encoding(self):
        import cv2
        _, jpeg = cv2.imencode(".jpg", self.frame)
        image = base64.b64encode(jpeg).decode()
        person = {"id": 42, "name": "Learner"}
        with patch("app.services.recognition.fr.face_encodings", return_value=[np.zeros(128)]), patch("app.services.recognition.load_known_faces", return_value=([np.zeros(128)], [person])):
            self.assertEqual(recognize_employee(image, [person])["id"], 42)
        self.locations.return_value = []
        with self.assertRaisesRegex(ValueError, "exactly one face"):
            recognize_employee(image, [person])

    def test_invalid_browser_image_is_rejected(self):
        with self.assertRaises(ValueError):
            recognize_employee("not base64!", [])
        with self.assertRaises(ValueError):
            recognize_employee(base64.b64encode(b"not an image").decode(), [])


if __name__ == "__main__":
    unittest.main()
