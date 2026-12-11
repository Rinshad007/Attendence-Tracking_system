from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.attendance import AttendanceCreate, AttendanceResponse
from app.crud import attendance as attendance_crud

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


# Employee Check-in
@router.post("/check-in", response_model=AttendanceResponse)
def check_in(
    data: AttendanceCreate,
    db: Session = Depends(get_db)
):
    attendance, message = attendance_crud.check_in_employee(
        db, data.employee_id
    )

    if attendance is None:
        status_code = 404 if message == "Employee not found" else 409
        raise HTTPException(status_code=status_code, detail=message)

    return attendance


# Employee Check-out
@router.post("/check-out", response_model=AttendanceResponse)
def check_out(
    data: AttendanceCreate,
    db: Session = Depends(get_db)
):
    attendance, message = attendance_crud.check_out_employee(
        db, data.employee_id
    )

    if attendance is None:
        raise HTTPException(status_code=409, detail=message)

    return attendance


# Get all attendance records
@router.get("/", response_model=list[AttendanceResponse])
def get_all_attendance(db: Session = Depends(get_db)):
    return attendance_crud.get_all_attendance(db)


# Get attendance by employee ID
@router.get("/{employee_id}", response_model=list[AttendanceResponse])
def get_employee_attendance(
    employee_id: int,
    db: Session = Depends(get_db)
):
    return attendance_crud.get_employee_attendance(db, employee_id)