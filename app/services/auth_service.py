from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.models.user import User
from app.utils.security import verify_password, create_access_token


def login_user(db: Session, form_data: OAuth2PasswordRequestForm):
    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if user is None:
        return None

    if not verify_password(
        form_data.password,
        user.hashed_password
    ):
        return None

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }