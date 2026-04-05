from fastapi import HTTPException, Header
from sqlalchemy.orm import Session
from app.models.models import User




def verify_active_user(user: User) -> User:
    if user.status == "inactive":
        raise HTTPException(
            status_code=403,
            detail="Inactive user cannot perform operations"
        )
    return user


def verify_ownership(current_user: User, resource_user_id: int) -> bool:
    if current_user.role == "admin":
        return True
    if current_user.id != resource_user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied. You can only access your own resources"
        )
    return True