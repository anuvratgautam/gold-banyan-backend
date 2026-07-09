from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.shared.database.db import get_db
from app.shared.database.models import User
from app.users.schemas import CompleteProfileRequest
from app.shared.security.dependencies import get_current_user

router = APIRouter()

@router.post("/complete-profile")
def complete_profile(
    request: CompleteProfileRequest, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if request.name:
        current_user.name = request.name
    if request.email:
        existing = db.query(User).filter(User.email == request.email).first()
        if existing and existing.id != current_user.id:
            raise HTTPException(status_code=400, detail="Email already taken")
        current_user.email = request.email
    if request.city:
        current_user.city = request.city
    if request.state:
        current_user.state = request.state
        
    db.commit()
    db.refresh(current_user)
    
    return {
        "message": "Profile updated successfully.",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "city": current_user.city,
            "state": current_user.state
        }
    }
