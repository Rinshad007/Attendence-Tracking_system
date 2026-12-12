from datetime import date, time
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class AttendanceCreate(BaseModel):
    employee_id: int


class FaceAttendanceRequest(BaseModel):
    # The browser sends a small JPEG as base64 text, not an employee ID.
    image: str = Field(min_length=1, max_length=2_000_000)
    action: Literal["check-in", "check-out"] = "check-in"


class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    attendance_date: date
    check_in: time
    check_out: time | None = None
    status: str

    model_config = ConfigDict(from_attributes=True)
