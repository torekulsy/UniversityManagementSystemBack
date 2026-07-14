from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/fees", tags=["Fees"])
router.include_router(build_crud_router("fee_structures", ("Admin",)), prefix="/structures")
router.include_router(build_crud_router("student_fees", ("Admin", "Student", "Parent")), prefix="/student-fees")
router.include_router(build_crud_router("payments", ("Admin", "Student", "Parent")), prefix="/payments")
router.include_router(build_crud_router("invoices", ("Admin", "Student", "Parent")), prefix="/invoices")
