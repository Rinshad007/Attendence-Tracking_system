from sqlalchemy.orm import Session
from app.db.models import Employee
from app.schemas.employee import EmployeeCreate


def create_employee(db: Session, employee: EmployeeCreate):
    new_employee = Employee(
        name=employee.name,
        image_path=employee.image_path
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


def get_employees(db: Session):
    return db.query(Employee).all()


def get_employee(db: Session, employee_id: int):
    return db.query(Employee).filter(
        Employee.id == employee_id
    ).first()


def update_employee(db: Session, employee_id: int, employee: EmployeeCreate):
    db_employee = get_employee(db, employee_id)

    if db_employee is None:
        return None

    db_employee.name = employee.name
    db_employee.image_path = employee.image_path

    db.commit()
    db.refresh(db_employee)

    return db_employee


def delete_employee(db: Session, employee_id: int):
    db_employee = get_employee(db, employee_id)

    if db_employee is None:
        return None

    db.delete(db_employee)
    db.commit()

    return db_employee