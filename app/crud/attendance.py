from datetime import date, datetime
from sqlalchemy.orm import Session

from app.db.attendance_model import Attendance
from app.db.models import Employee


# Employee Check-in
def check_in_employee(db: Session, employee_id: int):

    # Verify employee exists
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        return None, "Employee not found"

    today = date.today()

    # Check existing attendance
    existing = db.query(Attendance).filter(
        Attendance.employee_id == employee_id,
        Attendance.attendance_date == today
    ).first()

    if existing:
        return None, "Attendance already marked today"

    attendance = Attendance(
        employee_id=employee_id,
        attendance_date=today,
        check_in=datetime.now().time(),
        status="Present"
    )

    db.add(attendance)
    db.commit()
    db.refresh(attendance)

    return attendance, "Check-in successful"


# Employee Check-out
def check_out_employee(db: Session, employee_id: int):

    today = date.today()

    attendance = db.query(Attendance).filter(
        Attendance.employee_id == employee_id,
        Attendance.attendance_date == today
    ).first()

    if not attendance:
        return None, "Employee has not checked in today"

    if attendance.check_out:
        return None, "Employee has already checked out"

    attendance.check_out = datetime.now().time()

    db.commit()
    db.refresh(attendance)

    return attendance, "Check-out successful"


# Get all attendance records
def get_all_attendance(db: Session):

    return db.query(Attendance).all()


# Get attendance by employee
def get_employee_attendance(db: Session, employee_id: int):

    return db.query(Attendance).filter(
        Attendance.employee_id == employee_id
    ).all()