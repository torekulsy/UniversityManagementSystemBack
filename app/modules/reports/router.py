from fastapi import APIRouter, Depends

from app.core.permissions import require_roles
from app.shared.response import ok


router = APIRouter(prefix="/reports", tags=["Reports"], dependencies=[Depends(require_roles("Admin", "Teacher"))])


@router.get("/summary")
def summary():
    return ok(
        {
            "reports": [
                "Student report",
                "Attendance report",
                "Result report",
                "Fee report",
                "Department-wise report",
            ]
        }
    )
