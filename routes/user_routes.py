from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta
from app.schema import userschema as schemas
from app.models.usermodel import User
from app.models import usermodel as models
from app.crud import usercrud as crud
from app.core import auth
from app.core.database import get_db
from fastapi.security import OAuth2PasswordRequestForm
from app.core.auth import create_reset_token, verify_reset_token, get_password_hash
import smtplib,random
from email.mime.text import MIMEText
from dotenv import load_dotenv
import os
from app.utils.email_utils import send_registration_email

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    return crud.create_user(db=db, user=user)



@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)  # username = email
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user: User = Depends(crud.get_current_active_user)):
    return current_user

@router.post("/forgot-password")
def forgot_password(request: schemas.ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate random 6-digit OTP
    otp = random.randint(100000, 999999)
    user.otp = otp  # save in DB (make sure 'otp' field exists in User model)
    db.commit()

    sender_email = os.getenv("EMAIL_USER")
    sender_password = os.getenv("EMAIL_PASS")

    if not sender_email or not sender_password:
        raise HTTPException(status_code=500, detail="Email credentials not loaded from .env")

    msg = MIMEText(f"Your password reset OTP is: {otp}")
    msg["Subject"] = "Password Reset OTP"
    msg["From"] = sender_email
    msg["To"] = user.email

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
    except Exception as e:
        print("Email send failed:", e)
        raise HTTPException(status_code=500, detail="Error sending email")

    return {"message": "OTP sent to your email"}

# 🔑 Reset password
@router.post("/reset-password")
def reset_password(request: schemas.ResetPasswordRequest, db: Session = Depends(get_db)):
    # 1️⃣ Find user
    user = db.query(models.User).filter(models.User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 2️⃣ Check OTP
    if user.otp != request.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    # 3️⃣ Update password
    user.password = get_password_hash(request.new_password)
    user.otp = None  # clear OTP after successful reset
    db.commit()

    return {"message": "Password reset successful"}