from typing import List

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    credit: Mapped[float] = mapped_column(Float, default=2.0)
    teacher_name: Mapped[str] = mapped_column(String(50), default="")

    grades: Mapped[List["Grade"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )
