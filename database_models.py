from database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String

#Todo db models
class todo(Base):
    __tablename__="todos"
    id: Mapped[int] = mapped_column(Integer,primary_key=True, index=True,unique= True, nullable=False)
    name: Mapped[str] = mapped_column(String(50),nullable=False)
    description: Mapped[str] = mapped_column(String(100),nullable=False)
    user_id: Mapped[int] = mapped_column(Integer,nullable=False)

#user db models
class user(Base):
    __tablename__="users"
    id: Mapped[int] = mapped_column(Integer,primary_key=True, index=True,unique= True, nullable=False)
    username: Mapped[str] = mapped_column(String(50),nullable=False)
    password: Mapped[str] = mapped_column(String(255),nullable=False)
    email: Mapped[str] = mapped_column(String(50),nullable=False)

