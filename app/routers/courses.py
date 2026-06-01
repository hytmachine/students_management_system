from typing import Union

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Course, User

router = APIRouter(prefix="/courses", tags=["courses"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def list_courses(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    courses = db.query(Course).order_by(Course.code).all()
    return templates.TemplateResponse(
        "courses/list.html",
        {"request": request, "user": user, "courses": courses, "active": "courses"},
    )


@router.get("/create", response_class=HTMLResponse)
def create_form(
    request: Request,
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    return templates.TemplateResponse(
        "courses/form.html",
        {"request": request, "user": user, "course": None, "active": "courses"},
    )


@router.post("/create")
def create_course(
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    credit: float = Form(2.0),
    teacher_name: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    if db.query(Course).filter(Course.code == code.strip()).first():
        return templates.TemplateResponse(
            "courses/form.html",
            {
                "request": request,
                "user": user,
                "course": None,
                "error": f"课程编号 {code} 已存在",
                "active": "courses",
            },
            status_code=400,
        )
    db.add(
        Course(
            code=code.strip(),
            name=name.strip(),
            credit=credit,
            teacher_name=teacher_name.strip(),
        )
    )
    db.commit()
    return RedirectResponse(url="/courses", status_code=303)


@router.get("/{course_id}/edit", response_class=HTMLResponse)
def edit_form(
    course_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    course = db.get(Course, course_id)
    if not course:
        return RedirectResponse(url="/courses", status_code=303)
    return templates.TemplateResponse(
        "courses/form.html",
        {"request": request, "user": user, "course": course, "active": "courses"},
    )


@router.post("/{course_id}/edit")
def update_course(
    course_id: int,
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    credit: float = Form(2.0),
    teacher_name: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    course = db.get(Course, course_id)
    if not course:
        return RedirectResponse(url="/courses", status_code=303)
    existing = (
        db.query(Course)
        .filter(Course.code == code.strip(), Course.id != course_id)
        .first()
    )
    if existing:
        return templates.TemplateResponse(
            "courses/form.html",
            {
                "request": request,
                "user": user,
                "course": course,
                "error": f"课程编号 {code} 已存在",
                "active": "courses",
            },
            status_code=400,
        )
    course.code = code.strip()
    course.name = name.strip()
    course.credit = credit
    course.teacher_name = teacher_name.strip()
    db.commit()
    return RedirectResponse(url="/courses", status_code=303)


@router.post("/{course_id}/delete")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    course = db.get(Course, course_id)
    if course:
        db.delete(course)
        db.commit()
    return RedirectResponse(url="/courses", status_code=303)
