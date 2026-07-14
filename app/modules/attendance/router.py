from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/attendance", tags=["Attendance"])
router.include_router(build_crud_router("attendance_sessions", ("Admin", "Teacher")), prefix="/sessions")
router.include_router(build_crud_router("attendance_records", ("Admin", "Teacher", "Student", "Parent")), prefix="/records")
