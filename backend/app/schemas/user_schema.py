
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)
    city: str
    address: Optional[str] = None
    diet: str = "nonveg"
    allergens: list[str] = []
    budget: float = 500


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    city: str
    diet: str

    model_config = {"from_attributes": True}
