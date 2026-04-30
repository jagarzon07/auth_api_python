from pydantic import BaseModel, Field
from typing import Optional


class LoginRequest(BaseModel):
    """Request schema for login endpoint."""
    
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    """Response schema for user data."""
    
    id: int
    name: str
    username: str
    role: str
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    
    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Response schema for login endpoint."""
    
    accessToken: str
    refreshToken: str
    user: UserResponse


class RefreshResponse(BaseModel):
    """Response schema for refresh endpoint."""
    
    accessToken: str


class AuthResponse(BaseModel):
    """Response schema for auth validation endpoint."""
    
    authenticated: bool
    user: Optional[UserResponse] = None
