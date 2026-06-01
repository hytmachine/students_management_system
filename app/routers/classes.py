from typing import Union

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Clazz, User

router = APIRouter(prefix="/classes", tags=["classes"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def list_classes(
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    classes = db.query(Clazz).order_by(Clazz.grade_year.desc(), Clazz.name).all()
    return templates.TemplateResponse(
        "classes/list.html",
        {"request": request, "user": user, "classes": classes, "active": "classes"},
    )


@router.get("/create", response_class=HTMLResponse)
def create_form(
    request: Request,
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    return templates.TemplateResponse(
        "classes/form.html",
        {"request": request, "user": user, "clazz": None, "active": "classes"},
    )


@router.post("/create")
def create_class(
    request: Request,
    name: str = Form(...),
    grade_year: str = Form(...),
    department: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    if db.query(Clazz).filter(Clazz.name == name.strip()).first():
        return templates.TemplateResponse(
            "classes/form.html",
            {
                "request": request,
                "user": user,
                "clazz": None,
                "error": f"班级 {name} 已存在",
                "active": "classes",
            },
            status_code=400,
        )
    db.add(
        Clazz(
            name=name.strip(),
            grade_year=grade_year.strip(),
            department=department.strip(),
        )
    )
    db.commit()
    return RedirectResponse(url="/classes", status_code=303)


@router.get("/{class_id}/edit", response_class=HTMLResponse)
def edit_form(
    class_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    clazz = db.get(Clazz, class_id)
    if not clazz:
        return RedirectResponse(url="/classes", status_code=303)
    return templates.TemplateResponse(
        "classes/form.html",
        {"request": request, "user": user, "clazz": clazz, "active": "classes"},
    )


@router.post("/{class_id}/edit")
def update_class(
    class_id: int,
    request: Request,
    name: str = Form(...),
    grade_year: str = Form(...),
    department: str = Form(""),
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    clazz = db.get(Clazz, class_id)
    if not clazz:
        return RedirectResponse(url="/classes", status_code=303)
    existing = (
        db.query(Clazz).filter(Clazz.name == name.strip(), Clazz.id != class_id).first()
    )
    if existing:
        return templates.TemplateResponse(
            "classes/form.html",
            {
                "request": request,
                "user": user,
                "clazz": clazz,
                "error": f"班级 {name} 已存在",
                "active": "classes",
            },
            status_code=400,
        )
    clazz.name = name.strip()
    clazz.grade_year = grade_year.strip()
    clazz.department = department.strip()
    db.commit()
    return RedirectResponse(url="/classes", status_code=303)


@router.post("/{class_id}/delete")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    user: Union[User, RedirectResponse] = Depends(get_current_user),
):
    if isinstance(user, RedirectResponse):
        return user
    clazz = db.get(Clazz, class_id)
    if clazz:
        db.delete(clazz)
        db.commit()
    return RedirectResponse(url="/classes", status_code=303)
