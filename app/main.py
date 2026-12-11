from fastapi import FastAPI

from app.db.database import engine
from app.db.models import Base, Employee
from app.db.attendance_model import Attendance
from app.api.employees import router as employee_router
from app.api.attendance import router as attendance_router

app = FastAPI(
    title="Employee Attendance API",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Register employee routes
app.include_router(employee_router)
app.include_router(attendance_router)

@app.get("/")
def root():
    return {
        "message": "Employee Attendance API is running"
    }