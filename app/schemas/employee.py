from pydantic import BaseModel, ConfigDict, Field


class EmployeeCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    image_path: str | None = None


class EmployeeResponse(BaseModel):
    id: int
    name: str
    image_path: str | None = None

    model_config = ConfigDict(from_attributes=True)
