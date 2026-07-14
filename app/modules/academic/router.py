from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/academic", tags=["Academic"])
roles = ("Admin", "Teacher")

router.include_router(build_crud_router("departments", roles), prefix="/departments")
router.include_router(build_crud_router("programs", roles), prefix="/programs")
router.include_router(build_crud_router("semesters", roles), prefix="/semesters")
router.include_router(build_crud_router("courses", roles), prefix="/courses")
router.include_router(build_crud_router("class_sections", roles), prefix="/classes")
router.include_router(build_crud_router("student_enrollments", roles), prefix="/student-enrollments")
router.include_router(build_crud_router("teacher_course_assignments", roles), prefix="/teacher-course-assignments")
