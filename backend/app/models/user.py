
from sqlalchemy import Column, String, Integer, Float, JSON
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    email = Column(String, unique=True, index=True, nullable=False)

    hashed_password = Column(String, nullable=False)

    address = Column(String, nullable=True)

    diet = Column(String, default="nonveg")

    allergens = Column(JSON, default=list)

    city = Column(String, nullable=False)

    budget = Column(Float, default=500)
