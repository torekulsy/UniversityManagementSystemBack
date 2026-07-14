from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/notifications", tags=["Notifications"])
router.include_router(build_crud_router("notifications", ("Admin", "Teacher", "Student", "Parent")))
