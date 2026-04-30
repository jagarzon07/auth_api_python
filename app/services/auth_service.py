from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Service for authentication operations."""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password."""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + AuthService._parse_expiration(settings.JWT_EXPIRATION)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + AuthService._parse_expiration(settings.REFRESH_TOKEN_EXPIRATION)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.REFRESH_TOKEN_SECRET, algorithm="HS256")
        return encoded_jwt
    
    @staticmethod
    def _parse_expiration(expiration_str: str) -> timedelta:
        """Parse expiration string (e.g., '30m', '1d') to timedelta."""
        expiration_str = expiration_str.strip().lower()
        
        if expiration_str.endswith('m'):
            minutes = int(expiration_str[:-1])
            return timedelta(minutes=minutes)
        elif expiration_str.endswith('h'):
            hours = int(expiration_str[:-1])
            return timedelta(hours=hours)
        elif expiration_str.endswith('d'):
            days = int(expiration_str[:-1])
            return timedelta(days=days)
        else:
            # Default to 30 minutes if format is not recognized
            return timedelta(minutes=30)
    
    @staticmethod
    def verify_access_token(token: str) -> Optional[dict]:
        """Verify and decode an access token."""
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def verify_refresh_token(token: str) -> Optional[dict]:
        """Verify and decode a refresh token."""
        try:
            payload = jwt.decode(token, settings.REFRESH_TOKEN_SECRET, algorithms=["HS256"])
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def login(db: Session, username: str, password: str) -> Optional[dict]:
        """Authenticate user and return tokens."""
        user = db.query(User).filter(User.username == username).first()
        
        if not user or not AuthService.verify_password(password, user.password):
            return None
        
        # Create tokens
        payload = {"sub": str(user.id), "username": user.username, "role": user.role}
        access_token = AuthService.create_access_token(payload)
        refresh_token = AuthService.create_refresh_token(payload)
        
        # Save refresh token to database
        user.refresh_token = refresh_token
        db.commit()
        
        return {
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "user": user.to_dict()
        }
    
    @staticmethod
    def refresh(db: Session, refresh_token: str) -> Optional[dict]:
        """Refresh access token using refresh token."""
        payload = AuthService.verify_refresh_token(refresh_token)
        
        if not payload:
            return None
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()
        
        if not user or user.refresh_token != refresh_token:
            return None
        
        # Create new access token
        new_payload = {"sub": str(user.id), "username": user.username, "role": user.role}
        access_token = AuthService.create_access_token(new_payload)
        
        return {"accessToken": access_token}
    
    @staticmethod
    def logout(db: Session, refresh_token: str) -> bool:
        """Logout user by removing refresh token."""
        payload = AuthService.verify_refresh_token(refresh_token)
        
        if not payload:
            return False
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()
        
        if user:
            user.refresh_token = None
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def get_user_from_token(db: Session, token: str) -> Optional[User]:
        """Get user from access token."""
        payload = AuthService.verify_access_token(token)
        
        if not payload:
            return None
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id)).first()
        
        return user
