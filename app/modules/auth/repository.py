from sqlalchemy import text
from sqlalchemy.orm import Session


USER_COLUMNS = """
    UserId,
    FullName,
    Email,
    Phone,
    PasswordHash,
    ProfilePhotoUrl,
    IsActive
"""


def _normalize_user(row) -> dict | None:
    if not row:
        return None
    data = dict(row._mapping)
    return {
        "id": data.get("UserId"),
        "full_name": data.get("FullName"),
        "email": data.get("Email"),
        "phone": data.get("Phone"),
        "profile_photo_url": data.get("ProfilePhotoUrl"),
        "is_active": data.get("IsActive"),
        "password_hash": data.get("PasswordHash"),
    }


def get_user_by_username(db: Session, username: str) -> dict | None:
    query = text(
        f"""
        SELECT TOP 1 {USER_COLUMNS}
        FROM Users
        WHERE Email = :username OR Phone = :username
        """
    )
    return _normalize_user(db.execute(query, {"username": username}).first())


def get_user_by_id(db: Session, user_id: str) -> dict | None:
    query = text(f"SELECT TOP 1 {USER_COLUMNS} FROM Users WHERE UserId = :user_id")
    user = _normalize_user(db.execute(query, {"user_id": user_id}).first())
    if user:
        user["roles"] = get_user_roles(db, user_id)
    return user


def get_user_roles(db: Session, user_id: str) -> list[str]:
    query = text(
        """
        SELECT r.RoleName
        FROM UserRoles ur
        INNER JOIN Roles r ON r.RoleId = ur.RoleId
        WHERE ur.UserId = :user_id
        """
    )
    try:
        return [row.RoleName for row in db.execute(query, {"user_id": user_id}).all()]
    except Exception:
        return []
