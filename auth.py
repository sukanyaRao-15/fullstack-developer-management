from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
import models
import schemas
from models import RefreshToken, User
from database import get_db
from datetime import datetime, timedelta, timezone
from security import (
    create_refresh_token,
    hash_password,
    verify_password,
    create_access_token,
    verify_refresh_token,
    get_current_user
)
from schemas import UserResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    # Check username
    existing_user = db.query(models.User).filter(
            or_(
                models.User.username == user.username,
                models.User.email == user.email
            )
        ).first()
    
    if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Username or email already exists"
            )

    # Hash password
    hashed_password = hash_password(user.password)

    new_user = models.User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password
        )
    
        # 4. Save to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
        # 5. Return registered user
    print("REGISTERED USER:", new_user)
    print("USER ID:", new_user.id)
    print("USER ROLE:", new_user.role)

    return new_user
    
@router.post("/login")
def login_user(
    login_data: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )
    if not verify_password(
        login_data.password,
        db_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(
        data={"sub": str(db_user.id)}
    )

    refresh_token = create_refresh_token(
        data={"sub": str(db_user.id)}
    )

    refresh_token_record = RefreshToken(
    user_id=db_user.id,
    token=refresh_token,
    is_revoked=False,
    expires_at=datetime.now(timezone.utc) + timedelta(days=7)
    )

    db.add(refresh_token_record)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }



@router.post("/refresh")
def refresh_access_token(
    refresh_data: schemas.RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        payload = verify_refresh_token(
            refresh_data.refresh_token
        )
        user_id = int(payload.get("sub"))

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    # 1. Find the refresh token in the database
    db_refresh_token = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_data.refresh_token,
        RefreshToken.user_id == user_id
    ).first()

    if not db_refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token not found"
        )

    # 2. Check whether token was already revoked
    if db_refresh_token.is_revoked:
        raise HTTPException(
            status_code=401,
            detail="Refresh token has been revoked"
        )

    # 3. Check database expiry
    expiry = db_refresh_token.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=401,
            detail="Refresh token has expired"
        )

    # 4. Find the user
    db_user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    # 5. Generate new tokens
    new_access_token = create_access_token(
        data={"sub": str(db_user.id)}
    )

    new_refresh_token = create_refresh_token(
        data={"sub": str(db_user.id)}
    )

    # 6. Revoke old refresh token
    db_refresh_token.is_revoked = True

    # 7. Save new refresh token
    new_refresh_record = RefreshToken(
        user_id=db_user.id,
        token=new_refresh_token,
        is_revoked=False,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)
    )

    db.add(new_refresh_record)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    # 8. Return new tokens
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: models.User = Depends(get_current_user)
):
    return current_user