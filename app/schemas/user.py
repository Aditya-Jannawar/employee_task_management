from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    # Allows Pydantic to read values from SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)
