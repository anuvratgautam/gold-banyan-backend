from pydantic import BaseModel
from typing import Optional, List

class OTPRequest(BaseModel):
    phone: str

class OTPVerify(BaseModel):
    phone: str
    otp: str

class UserProfileMissing(BaseModel):
    id: int
    phone: str
    name: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None

class LoginResponse(BaseModel):
    token: str
    requires_onboarding: bool
    missing_fields: List[str]
    user: UserProfileMissing
