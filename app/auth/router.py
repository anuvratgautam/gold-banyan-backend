from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from app.shared.database.db import get_db
from app.shared.database.models import User, UserOTP
from app.auth.schemas import OTPRequest, OTPVerify, LoginResponse, UserProfileMissing
from app.shared.utils.sms import generate_otp, send_sms
from app.shared.security.jwt import create_access_token

router = APIRouter()

@router.post("/request-otp")
def request_otp(request: OTPRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == request.phone).first()
    
    if not user:
        # Create user if they do not exist
        user = User(phone=request.phone)
        db.add(user)
        db.commit()
        db.refresh(user)
    
    otp = generate_otp()
    
    expires_at = datetime.utcnow() + timedelta(minutes=5)
    
    user_otp = UserOTP(phone=request.phone, otp=otp, expires_at=expires_at)
    db.add(user_otp)
    db.commit()
    
    send_sms(request.phone, f"Your Gold Banyan login OTP is: {otp}. It is valid for 5 minutes.")
    
    return {"message": "OTP sent successfully."}

@router.post("/verify-otp", response_model=LoginResponse)
def verify_otp(request: OTPVerify, db: Session = Depends(get_db)):
    otp_record = db.query(UserOTP).filter(
        UserOTP.phone == request.phone,
        UserOTP.otp == request.otp
    ).order_by(UserOTP.id.desc()).first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid OTP")
        
    if otp_record.expires_at and otp_record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")
        
    user = db.query(User).filter(User.phone == request.phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    access_token = create_access_token(data={"sub": str(user.id)})
    
    missing_fields = []
    if not user.email: missing_fields.append("email")
    if not user.name: missing_fields.append("name")
    if not user.city: missing_fields.append("city")
    if not user.state: missing_fields.append("state")
    
    requires_onboarding = len(missing_fields) > 0
    
    user.phone_verified = True
    db.commit()
    
    return LoginResponse(
        token=access_token,
        requires_onboarding=requires_onboarding,
        missing_fields=missing_fields,
        user=UserProfileMissing(
            id=user.id,
            phone=user.phone,
            name=user.name,
            email=user.email,
            city=user.city,
            state=user.state
        )
    )
