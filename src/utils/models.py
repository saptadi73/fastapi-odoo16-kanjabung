from sqlalchemy import Column, Integer, String, Boolean, DateTime
# from sqlalchemy.ext.declarative import declarative_base
from .database import Base
# Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    plain_password = Column(String, nullable=False)
    disabled = Column(Boolean, default=False)
    access_token = Column(String, nullable=True)
    access_token_expiry = Column(DateTime, nullable=True)
