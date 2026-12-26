from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app import database

class User(database.Base):
    __tablename__="users"

    id:Mapped[int]= mapped_column(
        Integer,
        primary_key=True
    )

    username:Mapped[str]= mapped_column(
        String(100),
        nullable=False
    )
    email:Mapped[str] = mapped_column(
        String(225),
        nullable=False,
        unique=True
    )
    phonenumber:Mapped[int]=mapped_column(
        Integer,
        nullable=True,
        unique=True
    )