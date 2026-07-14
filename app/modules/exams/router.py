from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/exams", tags=["Exams"])
router.include_router(build_crud_router("exam_questions", ("Admin", "Teacher")), prefix="/questions")
router.include_router(build_crud_router("exam_options", ("Admin", "Teacher")), prefix="/options")
router.include_router(build_crud_router("exam_submissions", ("Admin", "Teacher", "Student")), prefix="/submissions")
router.include_router(build_crud_router("exam_answers", ("Admin", "Teacher", "Student")), prefix="/answers")
router.include_router(build_crud_router("results", ("Admin", "Teacher", "Student", "Parent")), prefix="/grades")
router.include_router(build_crud_router("exams", ("Admin", "Teacher", "Student")), prefix="")
