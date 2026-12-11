from pydantic import BaseModel, ConfigDict


class EmployeeCreate(BaseModel):
    name: str
    image_path: str | None = None


class EmployeeResponse(BaseModel):
    id: int
    name: str
    image_path: str | None = None

    model_config = ConfigDict(from_attributes=True)