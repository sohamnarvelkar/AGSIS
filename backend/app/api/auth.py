"""AGSIS - Authentication Router"""
import logging
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database.session import get_db
from app.models.models import User
from app.schemas.schemas import UserRegister, UserLogin, TokenResponse, UserOut
from app.core.security import hash_password, verify_password, create_access_token, get_current_user_id
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
logger = logging.getLogger("agsis.api.auth")


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    # Check if email exists
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=data.email.strip().lower(),
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Email already registered")

    token = create_access_token({"sub": user.id, "email": user.email})
    logger.info(f"New user registered: {user.id}")
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_admin=user.is_admin,
        is_demo=user.is_demo,
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    token = create_access_token({"sub": user.id, "email": user.email})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_admin=user.is_admin,
        is_demo=user.is_demo,
    )


@router.post("/demo", response_model=TokenResponse)
async def demo_login(db: AsyncSession = Depends(get_db)):
    """Demo mode login for hackathon judges - no registration required."""
    if not settings.DEMO_MODE_ENABLED:
        raise HTTPException(status_code=404, detail="Demo mode not enabled")

    result = await db.execute(select(User).where(User.email == settings.DEMO_USER_EMAIL))
    demo_user = result.scalar_one_or_none()

    if not demo_user:
        demo_user = User(
            email=settings.DEMO_USER_EMAIL,
            hashed_password=hash_password(settings.DEMO_USER_PASSWORD),
            full_name="Demo User (Priya Deshmukh - Fictional)",
            is_demo=True,
        )
        db.add(demo_user)
        try:
            await db.commit()
            await db.refresh(demo_user)
        except IntegrityError:
            await db.rollback()
            res2 = await db.execute(select(User).where(User.email == settings.DEMO_USER_EMAIL))
            demo_user = res2.scalar_one()

    token = create_access_token({"sub": demo_user.id, "email": demo_user.email})
    return TokenResponse(
        access_token=token,
        user_id=demo_user.id,
        email=demo_user.email,
        full_name=demo_user.full_name,
        is_admin=False,
        is_demo=True,
    )


@router.post("/logout")
async def logout(user_id: str = Depends(get_current_user_id)):
    """Logout current user session."""
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserOut)
async def get_me(user_id: str = Depends(get_current_user_id), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
