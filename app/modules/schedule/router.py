from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/schedule", tags=["Schedule"])
router.include_router(build_crud_router("rooms", ("Admin", "Teacher")), prefix="/rooms")
router.include_router(build_crud_router("class_schedules", ("Admin", "Teacher", "Student", "Parent")), prefix="/classes")
router.include_router(build_crud_router("schedule_change_requests", ("Admin", "Teacher")), prefix="/change-requests")
