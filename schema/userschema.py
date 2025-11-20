from pydantic import BaseModel, EmailStr, Field
from datetime import datetime, date
from typing import Optional

class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str
    role: Optional[str] = "user" 
   

class UserCreate(UserBase):
    hashed_password: str = Field(..., min_length=6)

class UserResponse(UserBase):
    id: int
    
    
class UserLogin(BaseModel):
    email:  EmailStr
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
     email: EmailStr
     otp: int
     new_password: str

