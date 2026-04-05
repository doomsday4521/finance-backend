from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.db.database import get_db
from app.models.models import User
from app.schemas.schemas import RecordCreate, RecordUpdate, RecordResponse
from app.core.rbac import require_permission
from app.core.limiter import limiter
from app.core.constants import ERROR_NOT_FOUND, ERROR_FORBIDDEN
from app.services import record_service

router = APIRouter(prefix="/records", tags=["Records"])


@router.post("/", response_model=RecordResponse)
@limiter.limit("10/minute")
async def create_record(
    request: Request,
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("write"))
):
    return record_service.create_record(
        db,
        payload.amount,
        payload.type,
        payload.category,
        payload.date,
        payload.notes,
        current_user.id
    )


@router.get("/", response_model=list[RecordResponse])
def get_all_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("read")),
    type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    sort_by: Optional[str] = Query("date"),
    order: Optional[str] = Query("desc"),
    limit: int = Query(10),
    offset: int = Query(0)
):
    return record_service.get_all_records(
        db, current_user,
        type, category, start_date, end_date,
        sort_by, order, limit, offset
    )


@router.get("/{record_id}", response_model=RecordResponse)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("read"))
):
    result = record_service.get_record_by_id(db, record_id, current_user)
    if result.error == ERROR_NOT_FOUND:
        raise HTTPException(status_code=404, detail="Record not found")
    if result.error == ERROR_FORBIDDEN:
        raise HTTPException(status_code=403, detail="Access denied")
    return result.data


@router.put("/{record_id}", response_model=RecordResponse)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("write"))
):
    result = record_service.update_record(
        db, record_id, current_user,
        payload.amount, payload.type,
        payload.category, payload.date, payload.notes
    )
    if result.error == ERROR_NOT_FOUND:
        raise HTTPException(status_code=404, detail="Record not found")
    if result.error == ERROR_FORBIDDEN:
        raise HTTPException(status_code=403, detail="Access denied")
    return result.data


@router.delete("/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("delete"))
):
    result = record_service.delete_record(db, record_id, current_user)
    if result.error == ERROR_NOT_FOUND:
        raise HTTPException(status_code=404, detail="Record not found")
    if result.error == ERROR_FORBIDDEN:
        raise HTTPException(status_code=403, detail="Access denied")
    return result.data