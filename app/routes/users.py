from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.dependencies.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import create_user
from app.schemas.user import UpdateRoleRequest
from app.services.user_service import update_user_role
from app.dependencies.roles import require_roles
from app.core.roles import Roles

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.patch("/{user_id}/role")
def change_role(
    user_id: int,
    role_data: UpdateRoleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Roles.ADMIN))
):
    return update_user_role(
        db=db,
        user_id=user_id,
        role_name=role_data.role
    )