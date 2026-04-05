from sqlalchemy.orm import Session
from app.repositories import user_repository

def get_all_users(db: Session):
    return user_repository.get_all_users(db)

def get_user_by_id(db: Session, user_id: int):
    return user_repository.get_user_by_id(db, user_id)

def create_user(db: Session, name: str, role: str, status: str):
    return user_repository.create_user(db, name, role, status)

def update_user(db: Session, user_id: int, name: str = None, role: str = None, status: str = None):
    user = user_repository.get_user_by_id(db, user_id)
    if not user:
        return None
    return user_repository.update_user(db, user, name, role, status)

def delete_user(db: Session, user_id: int):
    user = user_repository.get_user_by_id(db, user_id)
    if not user:
        return None
    user_repository.delete_user(db, user)
    return {"message": "User deleted successfully"}