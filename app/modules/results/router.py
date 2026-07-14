from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/results", tags=["Results"])
router.include_router(build_crud_router("result_approval_logs", ("Admin", "Teacher")), prefix="/approvals")
router.include_router(build_crud_router("results", ("Admin", "Teacher", "Student", "Parent")))
