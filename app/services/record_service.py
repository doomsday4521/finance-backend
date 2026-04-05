from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.repositories import record_repository
from app.models.models import User, RecordType
from app.core.constants import ERROR_NOT_FOUND, ERROR_FORBIDDEN
from app.core.result import ServiceResult


def get_all_records(
    db: Session,
    current_user: User,
    type: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    sort_by: str = "date",
    order: str = "desc",
    limit: int = 10,
    offset: int = 0
):
    filters = {}
    if current_user.role != "admin":
        filters["user_id"] = current_user.id

    return record_repository.get_all_records(
        db, filters, type, category,
        start_date, end_date, sort_by, order, limit, offset
    )


def get_record_by_id(db: Session, record_id: int, current_user: User):
    record = record_repository.get_record_by_id(db, record_id)
    if not record:
        return ServiceResult(error=ERROR_NOT_FOUND)
    if current_user.role != "admin" and record.user_id != current_user.id:
        return ServiceResult(error=ERROR_FORBIDDEN)
    return ServiceResult(data=record)


def create_record(
    db: Session,
    amount: float,
    type: str,
    category: str,
    date: datetime,
    notes: Optional[str],
    user_id: int
):
    return record_repository.create_record(
        db, amount, type, category, date, notes, user_id
    )


def update_record(
    db: Session,
    record_id: int,
    current_user: User,
    amount: Optional[float] = None,
    type: Optional[str] = None,
    category: Optional[str] = None,
    date: Optional[datetime] = None,
    notes: Optional[str] = None
):
    record = record_repository.get_record_by_id(db, record_id)
    if not record:
        return ServiceResult(error=ERROR_NOT_FOUND)
    if current_user.role != "admin" and record.user_id != current_user.id:
        return ServiceResult(error=ERROR_FORBIDDEN)
    updated = record_repository.update_record(
        db, record, amount, type, category, date, notes
    )
    return ServiceResult(data=updated)


def delete_record(db: Session, record_id: int, current_user: User):
    record = record_repository.get_record_by_id(db, record_id)
    if not record:
        return ServiceResult(error=ERROR_NOT_FOUND)
    if current_user.role != "admin" and record.user_id != current_user.id:
        return ServiceResult(error=ERROR_FORBIDDEN)
    record_repository.delete_record(db, record)
    return ServiceResult(data={"message": "Record deleted successfully"})


def get_summary(
    db: Session,
    current_user: User,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    filters = {}
    if current_user.role != "admin":
        filters["user_id"] = current_user.id

    records = record_repository.get_records_for_summary(
        db, filters, start_date, end_date
    )

    total_income = sum(r.amount for r in records if r.type == RecordType.income)
    total_expense = sum(r.amount for r in records if r.type == RecordType.expense)
    net_balance = total_income - total_expense

    by_category = {}
    for r in records:
        by_category[r.category] = by_category.get(r.category, 0) + r.amount

    recent = sorted(records, key=lambda r: r.date, reverse=True)[:5]
    recent_activity = [
        {
            "id": r.id,
            "amount": r.amount,
            "type": r.type,
            "category": r.category,
            "date": r.date
        }
        for r in recent
    ]

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "net_balance": net_balance,
        "by_category": by_category,
        "recent_activity": recent_activity
    }