from datetime import date
from typing import Optional, Union

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Clazz, Student, User

router = APIRouter(prefix="/students", tags=["students"])
templates = Jinja2Templates(directory="app/templates")


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value or not value.strip():
        return None
    return date.fromisoformat(value)


@router.get("", response_class=HTMLResponse)
def list_students(
    request: Request,
    q: str = Query("", description="搜索学号或姓名"),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    query = db.query(Student).options(joinedload(Student.clazz))
    if q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(
            (Student.student_no.like(like)) | (Student.name.like(like))
        )
    students = query.order_by(Student.id.desc()).all()
    return templates.TemplateResponse(
        "students/list.html",
        {
            "request": request,
            "user": user,
            "students": students,
            "q": q,
            "active": "students",
        },
    )


@router.get("/create", response_class=HTMLResponse)
def create_form(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    classes = db.query(Clazz).order_by(Clazz.name).all()
    return templates.TemplateResponse(
        "students/form.html",
        {
            "request": request,
            "user": user,
            "student": None,
            "classes": classes,
            "active": "students",
        },
    )


@router.post("/create")
def create_student(
    request: Request,
    student_no: str = Form(...),
    name: str = Form(...),
    gender: str = Form("男"),
    birth_date: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    class_id: str = Form(""),
    enrolled_at: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    if db.query(Student).filter(Student.student_no == student_no).first():
        classes = db.query(Clazz).order_by(Clazz.name).all()
        return templates.TemplateResponse(
            "students/form.html",
            {
                "request": request,
                "user": user,
                "student": None,
                "classes": classes,
                "error": f"学号 {student_no} 已存在",
                "active": "students",
            },
            status_code=400,
        )
    student = Student(
        student_no=student_no.strip(),
        name=name.strip(),
        gender=gender,
        birth_date=_parse_date(birth_date),
        phone=phone.strip(),
        email=email.strip(),
        class_id=int(class_id) if class_id else None,
        enrolled_at=_parse_date(enrolled_at),
    )
    db.add(student)
    db.commit()
    return RedirectResponse(url="/students", status_code=303)


@router.get("/{student_id}/edit", response_class=HTMLResponse)
def edit_form(
    student_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    student = db.get(Student, student_id)
    if not student:
        return RedirectResponse(url="/students", status_code=303)
    classes = db.query(Clazz).order_by(Clazz.name).all()
    return templates.TemplateResponse(
        "students/form.html",
        {
            "request": request,
            "user": user,
            "student": student,
            "classes": classes,
            "active": "students",
        },
    )


@router.post("/{student_id}/edit")
def update_student(
    student_id: int,
    request: Request,
    student_no: str = Form(...),
    name: str = Form(...),
    gender: str = Form("男"),
    birth_date: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    class_id: str = Form(""),
    enrolled_at: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    student = db.get(Student, student_id)
    if not student:
        return RedirectResponse(url="/students", status_code=303)
    existing = (
        db.query(Student)
        .filter(Student.student_no == student_no, Student.id != student_id)
        .first()
    )
    if existing:
        classes = db.query(Clazz).order_by(Clazz.name).all()
        return templates.TemplateResponse(
            "students/form.html",
            {
                "request": request,
                "user": user,
                "student": student,
                "classes": classes,
                "error": f"学号 {student_no} 已被其他学生使用",
                "active": "students",
            },
            status_code=400,
        )
    student.student_no = student_no.strip()
    student.name = name.strip()
    student.gender = gender
    student.birth_date = _parse_date(birth_date)
    student.phone = phone.strip()
    student.email = email.strip()
    student.class_id = int(class_id) if class_id else None
    student.enrolled_at = _parse_date(enrolled_at)
    db.commit()
    return RedirectResponse(url="/students", status_code=303)


@router.post("/{student_id}/delete")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    student = db.get(Student, student_id)
    if student:
        db.delete(student)
        db.commit()
    return RedirectResponse(url="/students", status_code=303)
