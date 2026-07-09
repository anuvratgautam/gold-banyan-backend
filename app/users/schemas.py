from pydantic import BaseModel, EmailStr
from typing import Optional

class CompleteProfileRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    city: Optional[str] = None
    state: Optional[str] = None
