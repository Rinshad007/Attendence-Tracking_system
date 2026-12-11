from datetime import date, time
from pydantic import BaseModel, ConfigDict


class AttendanceCreate(BaseModel):
    employee_id: int


class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    attendance_date: date
    check_in: time
    check_out: time | None = None
    status: str

    model_config = ConfigDict(from_attributes=True)