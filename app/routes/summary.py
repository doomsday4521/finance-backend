from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.db.database import get_db
from app.models.models import User
from app.core.rbac import require_permission
from app.services import record_service

router = APIRouter(prefix="/summary", tags=["Summary"])


@router.get("/")
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("summary")),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    return record_service.get_summary(
        db,
        current_user,
        start_date,
        end_date
    )