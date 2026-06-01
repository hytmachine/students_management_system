from typing import Union

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Clazz, Course, Grade, Student, User

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    stats = {
        "students": db.query(func.count(Student.id)).scalar() or 0,
        "classes": db.query(func.count(Clazz.id)).scalar() or 0,
        "courses": db.query(func.count(Course.id)).scalar() or 0,
        "grades": db.query(func.count(Grade.id)).scalar() or 0,
    }
    recent_students = (
        db.query(Student)
        .options(joinedload(Student.clazz))
        .order_by(Student.created_at.desc())
        .limit(5)
        .all()
    )
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "stats": stats,
            "recent_students": recent_students,
            "active": "dashboard",
        },
    )
