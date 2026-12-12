from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db.database import engine
from app.db.models import Base
from app.db.attendance_model import Attendance
from app.api.employees import router as employee_router
from app.api.attendance import router as attendance_router
from app.services.face_service import IMAGE_PATH

app = FastAPI(
    title="Employee Attendance API",
    version="1.0.0"
)

app.mount("/images", StaticFiles(directory=str(IMAGE_PATH)), name="images")


# Allow React frontend to access FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Register routes
app.include_router(employee_router)
app.include_router(attendance_router)

@app.get("/")
def root():
    return {
        "message": "Employee Attendance API is running"
    }
