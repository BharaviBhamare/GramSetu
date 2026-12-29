
import uuid

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from database.models.user import User
from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
)


router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)


def format_user(user: User) -> UserResponse:
    return UserResponse(
        user_id=str(user.user_id),
        full_name=user.full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        role=user.role,
        preferred_language=user.preferred_language,
        account_status=user.account_status,
    )


def create_user_token(user: User) -> TokenResponse:
    token = create_access_token(str(user.user_id))

    return TokenResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=format_user(user),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    full_name = request.full_name.strip()

    email = (
        request.email.strip().lower()
        if request.email and request.email.strip()
        else None
    )

    mobile = (
        request.mobile_number.strip()
        if request.mobile_number and request.mobile_number.strip()
        else None
    )

    if not email and not mobile:
        raise HTTPException(
            status_code=400,
            detail="Provide an email address or mobile number.",
        )

    conditions = []

    if email:
        conditions.append(User.email == email)

    if mobile:
        conditions.append(User.mobile_number == mobile)

    existing_user = (
        db.query(User)
        .filter(or_(*conditions))
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with these details already exists.",
        )

    new_user = User(
        full_name=full_name,
        email=email,
        mobile_number=mobile,
        password_hash=hash_password(request.password),
        role="citizen",
        preferred_language=request.preferred_language,
        account_status="active",
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An account with these details already exists.",
        )

    return create_user_token(new_user)


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    identifier = request.identifier.strip()

    if "@" in identifier:
        user = (
            db.query(User)
            .filter(User.email == identifier.lower())
            .first()
        )
    else:
        user = (
            db.query(User)
            .filter(User.mobile_number == identifier)
            .first()
        )

    if not user or not user.password_hash:
        raise HTTPException(
            status_code=401,
            detail="Invalid login credentials.",
        )

    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid login credentials.",
        )

    if user.account_status != "active":
        raise HTTPException(
            status_code=403,
            detail="This account is not active.",
        )

    return create_user_token(user)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])

    except (jwt.PyJWTError, ValueError, TypeError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.user_id == user_id).first()

    if not user or user.account_status != "active":
        raise HTTPException(
            status_code=401,
            detail="User account not found or inactive.",
        )

    return format_user(user)
