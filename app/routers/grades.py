from datetime import date
from typing import Optional, Union

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Course, Grade, Student, User

router = APIRouter(prefix="/grades", tags=["grades"])
templates = Jinja2Templates(directory="app/templates")


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value or not value.strip():
        return None
    return date.fromisoformat(value)


@router.get("", response_class=HTMLResponse)
def list_grades(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    grades = (
        db.query(Grade)
        .options(joinedload(Grade.student), joinedload(Grade.course))
        .order_by(Grade.id.desc())
        .all()
    )
    return templates.TemplateResponse(
        "grades/list.html",
        {"request": request, "user": user, "grades": grades, "active": "grades"},
    )


@router.get("/create", response_class=HTMLResponse)
def create_form(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    students = db.query(Student).order_by(Student.student_no).all()
    courses = db.query(Course).order_by(Course.code).all()
    return templates.TemplateResponse(
        "grades/form.html",
        {
            "request": request,
            "user": user,
            "grade": None,
            "students": students,
            "courses": courses,
            "active": "grades",
        },
    )


@router.post("/create")
def create_grade(
    request: Request,
    student_id: int = Form(...),
    course_id: int = Form(...),
    score: float = Form(...),
    semester: str = Form(...),
    exam_date: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    grade = Grade(
        student_id=student_id,
        course_id=course_id,
        score=score,
        semester=semester.strip(),
        exam_date=_parse_date(exam_date),
    )
    db.add(grade)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        students = db.query(Student).order_by(Student.student_no).all()
        courses = db.query(Course).order_by(Course.code).all()
        return templates.TemplateResponse(
            "grades/form.html",
            {
                "request": request,
                "user": user,
                "grade": None,
                "students": students,
                "courses": courses,
                "error": "该学生在此学期的该课程成绩已存在",
                "active": "grades",
            },
            status_code=400,
        )
    return RedirectResponse(url="/grades", status_code=303)


@router.get("/{grade_id}/edit", response_class=HTMLResponse)
def edit_form(
    grade_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    grade = db.get(Grade, grade_id)
    if not grade:
        return RedirectResponse(url="/grades", status_code=303)
    students = db.query(Student).order_by(Student.student_no).all()
    courses = db.query(Course).order_by(Course.code).all()
    return templates.TemplateResponse(
        "grades/form.html",
        {
            "request": request,
            "user": user,
            "grade": grade,
            "students": students,
            "courses": courses,
            "active": "grades",
        },
    )


@router.post("/{grade_id}/edit")
def update_grade(
    grade_id: int,
    request: Request,
    student_id: int = Form(...),
    course_id: int = Form(...),
    score: float = Form(...),
    semester: str = Form(...),
    exam_date: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    grade = db.get(Grade, grade_id)
    if not grade:
        return RedirectResponse(url="/grades", status_code=303)
    grade.student_id = student_id
    grade.course_id = course_id
    grade.score = score
    grade.semester = semester.strip()
    grade.exam_date = _parse_date(exam_date)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        students = db.query(Student).order_by(Student.student_no).all()
        courses = db.query(Course).order_by(Course.code).all()
        return templates.TemplateResponse(
            "grades/form.html",
            {
                "request": request,
                "user": user,
                "grade": grade,
                "students": students,
                "courses": courses,
                "error": "该学生在此学期的该课程成绩已存在",
                "active": "grades",
            },
            status_code=400,
        )
    return RedirectResponse(url="/grades", status_code=303)


@router.post("/{grade_id}/delete")
def delete_grade(
    grade_id: int,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    grade = db.get(Grade, grade_id)
    if grade:
        db.delete(grade)
        db.commit()
    return RedirectResponse(url="/grades", status_code=303)
