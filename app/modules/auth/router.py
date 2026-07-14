from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.permissions import current_user
from app.core.security import create_access_token, verify_password
from app.database import get_db
from app.modules.auth.repository import get_user_by_username, get_user_roles
from app.modules.auth.schemas import LoginRequest
from app.shared.response import ok


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_username(db, payload.username)
    if not user or not verify_password(payload.password, user.get("password_hash")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    if user.get("is_active") is False:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")

    roles = get_user_roles(db, str(user["id"]))
    token = create_access_token(str(user["id"]), {"roles": roles})
    safe_user = {key: value for key, value in user.items() if key != "password_hash"}
    safe_user["roles"] = roles
    return ok({"access_token": token, "token_type": "bearer", "user": safe_user})


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return ok(user)


@router.post("/logout")
def logout():
    return ok(message="Logged out")
