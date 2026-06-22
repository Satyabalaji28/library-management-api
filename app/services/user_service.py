from sqlalchemy.orm import Session
from app.utils.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate
from app.models.role import Role
from app.core.roles import Roles
from app.models.role import Role
from fastapi import HTTPException


def create_user(db: Session, user: UserCreate):
    member_role = (
        db.query(Role)
        .filter(Role.name == Roles.MEMBER)
        .first()
    )

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password),
        role_id=member_role.id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def update_user_role(
    db: Session,
    user_id: int,
    role_name: str
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    role = (
        db.query(Role)
        .filter(Role.name == role_name)
        .first()
    )

    if role is None:
        raise HTTPException(
            status_code=404,
            detail="Role not found."
        )

    user.role_id = role.id

    db.commit()
    db.refresh(user)

    return user