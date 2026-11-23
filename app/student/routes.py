from typing import Annotated

import starlette.responses
from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.student.dependencies import get_user_require_session, require_min_role
from app.student.model import Student
from app.student.service import get_all_students, get_student, edit_student_by_id
from app.templates.templates import templates
from app.database import get_db

router = APIRouter(dependencies=[Depends(get_user_require_session)])

@router.get("/students")
def get_students(
        request: Request,
        db: Annotated[Session, Depends(get_db)],
):
    students = get_all_students(db)

    return templates.TemplateResponse(
        request=request,
        name="students_info.html",
        context={
            "students" : students
        }
    )

@router.get("/students/stats")
def get_student_stats(
        request: Request,
        db: Annotated[Session, Depends(get_db)]
):
    query = select(func.avg(Student.inf),
                   func.avg(Student.math),
                   func.max(Student.inf),
                   func.max(Student.math))

    avg_inf, avg_math, max_inf, max_math = db.execute(query).first()

    return templates.TemplateResponse(
        request=request,
        name="student_stats.html",
        context={
            "avg_inf" : avg_inf,
            "avg_math": avg_math,
            "max_inf" : max_inf,
            "max_math" : max_math
        }
    )

@router.get(
    "/students/{student_id}/edit",
    dependencies=[Depends(require_min_role("moderator"))]
)
def edit_student(
        student_id: int,
        request: Request,
        db: Annotated[Session, Depends(get_db)],
):
    student = get_student(db, student_id)

    if student is None:
        return starlette.responses.RedirectResponse(url="/students")

    return templates.TemplateResponse(
        request=request,
        name="student_edit.html",
        context={
            "student": student
        }
    )

@router.get("/students/{student_id}")
def get_student_info(
        student_id: int,
        request: Request,
        db: Annotated[Session, Depends(get_db)]
):
    student = get_student(db, student_id)

    if student is None:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        request=request,
        name="student_info.html",
        context={
            "student": student
        }
    )

@router.post(
    "/api/students/{student_id}/edit",
    dependencies=[Depends(require_min_role("moderator"))]
)
def edit_student(
        student_id: int,
        db: Annotated[Session, Depends(get_db)],
        math: Annotated[int, Form()],
        inf: Annotated[int, Form()],
):
    if get_student(db, student_id) is None:
        raise HTTPException(status_code=404)

    edit_student_by_id(db, student_id, math, inf)

    return starlette.responses.RedirectResponse(url="/students", status_code=303)