from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.modules.auth.router import router as auth_router
from app.modules.users.router import router as users_router
from app.modules.academic.router import router as academic_router
from app.modules.attendance.router import router as attendance_router
from app.modules.exams.router import router as exams_router
from app.modules.results.router import router as results_router
from app.modules.fees.router import router as fees_router
from app.modules.schedule.router import router as schedule_router
from app.modules.notifications.router import router as notifications_router
from app.modules.reports.router import router as reports_router


settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"success": True, "message": "API is running"}


app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(academic_router, prefix="/api")
app.include_router(attendance_router, prefix="/api")
app.include_router(exams_router, prefix="/api")
app.include_router(results_router, prefix="/api")
app.include_router(fees_router, prefix="/api")
app.include_router(schedule_router, prefix="/api")
app.include_router(notifications_router, prefix="/api")
app.include_router(reports_router, prefix="/api")
