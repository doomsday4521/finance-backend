from fastapi import HTTPException,Header
from app.db.database import get_db
from app.models.models import User
from app.core.security import verify_active_user
from sqlalchemy.orm import Session
from fastapi import Depends
ROLE_PERMISSIONS = {
    "viewer": ["read"],
    "analyst": ["read", "summary"],
    "admin": ["read", "write", "delete", "manage_users","summary"]
}

def get_current_user(x_user_id: int = Header(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == x_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    verify_active_user(user)
    return user


def require_permission(permission: str):
    def checker(current_user: User = Depends(get_current_user)):
        user_permissions = ROLE_PERMISSIONS.get(current_user.role, [])
        if permission not in user_permissions:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required permission: {permission}"
            )
        return current_user
    return checker