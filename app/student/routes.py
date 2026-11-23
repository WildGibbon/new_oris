from typing import Annotated

import starlette.responses
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.student.dependencies import get_user_require_session
from app.student.model import Student
from app.templates.templates import templates
from app.database import get_db

router = APIRouter(prefix="/students", dependencies=[Depends(get_user_require_session)])

@router.get("/")
def get_students(
        request: Request,
        db: Annotated[Session, Depends(get_db)],
):
    students = db.scalars(select(Student)).all()

    return templates.TemplateResponse(
        request=request,
        name="students_info.html",
        context={
            "students" : students
        }
    )

@router.get("/stats")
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

@router.get("/{student_id}")
def get_student_info(
        student_id: int,
        request: Request,
        db: Annotated[Session, Depends(get_db)]
):
    student = db.scalar(select(Student).where(Student.id == student_id))

    if student is None:
        return starlette.responses.RedirectResponse(url="/students")

    return templates.TemplateResponse(
        request=request,
        name="student_info.html",
        context={
            "student": student
        }
    )
