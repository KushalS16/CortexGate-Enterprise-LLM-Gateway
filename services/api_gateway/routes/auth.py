from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator

from services.api_gateway.core.auth import (
    create_access_token,
    get_password_hash,
    verify_password,
    get_db,
)

from shared.models.database import User, Tenant


router = APIRouter(prefix="/auth", tags=["auth"])


# =========================
# SCHEMA
# =========================

class UserCreate(BaseModel):
    email: str
    password: str
    tenant_id: str = "default"

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


# =========================
# ROUTES
# =========================

@router.post("/register")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    tenant = db.query(Tenant).filter(Tenant.id == user_data.tenant_id).first()
    if not tenant:
        tenant = Tenant(id=user_data.tenant_id, name=user_data.tenant_id)
        db.add(tenant)
        db.commit()

    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        tenant_id=user_data.tenant_id,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "user_id": user.id,
        "tenant_id": user.tenant_id,
        "email": user.email,
    }


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = create_access_token(
        data={"sub": str(user.id), "tenant_id": user.tenant_id}
    )

    return {"access_token": access_token, "token_type": "bearer"}