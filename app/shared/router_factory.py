from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database import get_db
from app.shared.crud import create_row, delete_row, get_row, list_rows, table_exists, table_schema, update_row
from app.shared.response import ok


def build_crud_router(table_name: str, allowed_roles: tuple[str, ...]) -> APIRouter:
    router = APIRouter(dependencies=[Depends(require_roles(*allowed_roles))])

    @router.get("/")
    def list_items(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
        if not table_exists(db, table_name):
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' was not found")
        return ok(list_rows(db, table_name, page, page_size))

    @router.get("/schema")
    def read_schema(db: Session = Depends(get_db)):
        if not table_exists(db, table_name):
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' was not found")
        return ok(table_schema(db, table_name))

    @router.get("/{item_id}")
    def read_item(item_id: str, db: Session = Depends(get_db)):
        item = get_row(db, table_name, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Record not found")
        return ok(item)

    @router.post("/")
    def create_item(payload: dict, db: Session = Depends(get_db)):
        try:
            return ok(create_row(db, table_name, payload), "Created")
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(getattr(exc, "orig", exc)))

    @router.put("/{item_id}")
    def update_item(item_id: str, payload: dict, db: Session = Depends(get_db)):
        try:
            item = update_row(db, table_name, item_id, payload)
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(getattr(exc, "orig", exc)))
        if not item:
            raise HTTPException(status_code=404, detail="Record not found")
        return ok(item, "Updated")

    @router.delete("/{item_id}")
    def remove_item(item_id: str, db: Session = Depends(get_db)):
        try:
            delete_row(db, table_name, item_id)
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(getattr(exc, "orig", exc)))
        return ok(message="Deleted")

    return router
