from typing import List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Clazz(Base):
    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    grade_year: Mapped[str] = mapped_column(String(20))  # 如 2024
    department: Mapped[str] = mapped_column(String(100), default="")

    students: Mapped[List["Student"]] = relationship(back_populates="clazz")
