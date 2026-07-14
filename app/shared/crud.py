from sqlalchemy import MetaData, Table, func, inspect, select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash


metadata = MetaData()


def _key(name: str) -> str:
    return name.replace("_", "").lower()


def resolve_table_name(db: Session, table_name: str) -> str:
    names = inspect(db.bind).get_table_names()
    requested = _key(table_name)
    for name in names:
        if _key(name) == requested:
            return name
    return table_name


def table_exists(db: Session, table_name: str) -> bool:
    return _key(resolve_table_name(db, table_name)) == _key(table_name) and inspect(db.bind).has_table(resolve_table_name(db, table_name))


def get_table(db: Session, table_name: str) -> Table:
    actual_name = resolve_table_name(db, table_name)
    return Table(actual_name, metadata, autoload_with=db.bind, extend_existing=True)


def primary_key_name(table: Table) -> str:
    keys = [column.name for column in table.primary_key.columns]
    return keys[0] if keys else "id"


def row_to_dict(row) -> dict:
    return dict(row._mapping)


def table_schema(db: Session, table_name: str) -> dict:
    table = get_table(db, table_name)
    pk = primary_key_name(table)
    foreign_keys = {}
    for fk in inspect(db.bind).get_foreign_keys(table.name):
        referred_table = fk.get("referred_table")
        referred_columns = fk.get("referred_columns") or []
        for constrained_column in fk.get("constrained_columns") or []:
            foreign_keys[constrained_column] = {
                "table": referred_table,
                "column": referred_columns[0] if referred_columns else None,
            }
    columns = []
    for column in table.columns:
        has_default = column.default is not None or column.server_default is not None
        is_identity = bool(getattr(column, "identity", None)) or column.autoincrement is True
        audit_column = column.name.lower() in {"createdat", "updatedat", "lastloginat"}
        is_read_only = column.primary_key or is_identity or column.computed is not None or audit_column
        columns.append(
            {
                "name": column.name,
                "type": str(column.type),
                "nullable": column.nullable,
                "primary_key": column.name == pk,
                "has_default": has_default,
                "read_only": is_read_only,
                "required": not column.nullable and not has_default and not is_read_only,
                "foreign_key": foreign_keys.get(column.name),
            }
        )
    return {"table": table.name, "primary_key": pk, "columns": columns}


def list_rows(db: Session, table_name: str, page: int = 1, page_size: int = 20) -> dict:
    table = get_table(db, table_name)
    pk = primary_key_name(table)
    offset = max(page - 1, 0) * page_size
    total = db.execute(select(func.count()).select_from(table)).scalar_one()
    rows = db.execute(select(table).order_by(table.c[pk]).offset(offset).limit(page_size)).all()
    return {"items": [row_to_dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}


def get_row(db: Session, table_name: str, row_id: str) -> dict | None:
    table = get_table(db, table_name)
    pk = primary_key_name(table)
    row = db.execute(select(table).where(table.c[pk] == row_id)).first()
    return row_to_dict(row) if row else None


def create_row(db: Session, table_name: str, payload: dict) -> dict:
    table = get_table(db, table_name)
    allowed = {column.name for column in table.columns if not column.primary_key and column.computed is None}
    values = {key: value for key, value in payload.items() if key in allowed}
    if table.name.lower() == "users" and values.get("PasswordHash") and not str(values["PasswordHash"]).startswith("$2"):
        values["PasswordHash"] = get_password_hash(str(values["PasswordHash"]))
    result = db.execute(table.insert().values(**values))
    db.commit()
    inserted_id = result.inserted_primary_key[0] if result.inserted_primary_key else None
    return get_row(db, table_name, inserted_id) if inserted_id is not None else values


def update_row(db: Session, table_name: str, row_id: str, payload: dict) -> dict | None:
    table = get_table(db, table_name)
    pk = primary_key_name(table)
    values = {key: value for key, value in payload.items() if key in table.c and key != pk}
    if table.name.lower() == "users" and values.get("PasswordHash") and not str(values["PasswordHash"]).startswith("$2"):
        values["PasswordHash"] = get_password_hash(str(values["PasswordHash"]))
    db.execute(table.update().where(table.c[pk] == row_id).values(**values))
    db.commit()
    return get_row(db, table_name, row_id)


def delete_row(db: Session, table_name: str, row_id: str) -> None:
    table = get_table(db, table_name)
    pk = primary_key_name(table)
    db.execute(table.delete().where(table.c[pk] == row_id))
    db.commit()
