from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.models.models import Record


def get_all_records(
    db: Session,
    filters: dict,
    type: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    sort_by: str = "date",
    order: str = "desc",
    limit: int = 10,
    offset: int = 0
):
    query = db.query(Record)

    # Apply ownership filter if present
    if "user_id" in filters:
        query = query.filter(Record.user_id == filters["user_id"])

    if type:
        query = query.filter(Record.type == type)
    if category:
        query = query.filter(Record.category == category)
    if start_date:
        query = query.filter(Record.date >= start_date)
    if end_date:
        query = query.filter(Record.date <= end_date)

    if sort_by == "amount":
        query = query.order_by(
            Record.amount.desc() if order == "desc" else Record.amount.asc()
        )
    else:
        query = query.order_by(
            Record.date.desc() if order == "desc" else Record.date.asc()
        )

    return query.offset(offset).limit(limit).all()


def get_record_by_id(db: Session, record_id: int):
    return db.query(Record).filter(Record.id == record_id).first()


def create_record(
    db: Session,
    amount: float,
    type: str,
    category: str,
    date: datetime,
    notes: Optional[str],
    user_id: int
):
    record = Record(
        amount=amount,
        type=type,
        category=category,
        date=date,
        notes=notes,
        user_id=user_id
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_record(
    db: Session,
    record: Record,
    amount: Optional[float] = None,
    type: Optional[str] = None,
    category: Optional[str] = None,
    date: Optional[datetime] = None,
    notes: Optional[str] = None
):
    if amount is not None:
        record.amount = amount
    if type is not None:
        record.type = type
    if category is not None:
        record.category = category
    if date is not None:
        record.date = date
    if notes is not None:
        record.notes = notes

    db.commit()
    db.refresh(record)
    return record


def delete_record(db: Session, record: Record):
    db.delete(record)
    db.commit()


def get_records_for_summary(
    db: Session,
    filters: dict,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    query = db.query(Record)

    if "user_id" in filters:
        query = query.filter(Record.user_id == filters["user_id"])
    if start_date:
        query = query.filter(Record.date >= start_date)
    if end_date:
        query = query.filter(Record.date <= end_date)

    return query.all()