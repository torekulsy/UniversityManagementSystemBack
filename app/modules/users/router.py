from fastapi import APIRouter

from app.shared.router_factory import build_crud_router


router = APIRouter(prefix="/users", tags=["Users"])
router.include_router(build_crud_router("roles", ("Admin",)), prefix="/roles")
router.include_router(build_crud_router("user_roles", ("Admin",)), prefix="/user-roles")
router.include_router(build_crud_router("students", ("Admin", "Teacher")), prefix="/students")
router.include_router(build_crud_router("teachers", ("Admin",)), prefix="/teachers")
router.include_router(build_crud_router("parents", ("Admin",)), prefix="/parents")
router.include_router(build_crud_router("parent_students", ("Admin",)), prefix="/parent-students")
router.include_router(build_crud_router("users", ("Admin",)))
