from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.database import get_db
from app.schemas.employee import EmployeeCreate, EmployeeResponse
from app.crud import employee as employee_crud
from app.schemas.face import FaceRegisterRequest
from app.services.face_service import capture_face


router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


@router.post("/", response_model=EmployeeResponse)
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):
    return employee_crud.create_employee(db, employee)


@router.get("/", response_model=list[EmployeeResponse])
def get_employees(db: Session = Depends(get_db)):
    return employee_crud.get_employees(db)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = employee_crud.get_employee(db, employee_id)

    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):
    updated_employee = employee_crud.update_employee(
        db, employee_id, employee
    )

    if updated_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    return updated_employee


@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    try:
        deleted_employee = employee_crud.delete_employee(db, employee_id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This employee has attendance records and cannot be deleted."
        )

    if deleted_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    return {"message": "Employee deleted successfully"}


@router.post("/register-face")
def register_face(
    data: FaceRegisterRequest,
    db: Session = Depends(get_db)
):
    success, result = capture_face(data.name)

    if not success:
        raise HTTPException(status_code=400, detail=result)

    employee = EmployeeCreate(
        name=data.name,
        image_path=result
    )

    created_employee = employee_crud.create_employee(db, employee)

    return {
        "message": "Employee registered successfully",
        "employee": created_employee
    }
