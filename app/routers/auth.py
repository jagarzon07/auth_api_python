from fastapi import APIRouter, Depends, HTTPException, Response, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.schemas.auth import LoginRequest, LoginResponse, RefreshResponse, AuthResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
    response: Response = None
):
    """
    Login endpoint.
    
    Returns JWT access token and refresh token as cookies.
    """
    result = AuthService.login(db, login_data.username, login_data.password)
    
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Set cookies
    access_token = result["accessToken"]
    refresh_token = result["refreshToken"]
    
    # Calculate max age for cookies
    jwt_expires = AuthService._parse_expiration(settings.JWT_EXPIRATION)
    refresh_expires = AuthService._parse_expiration(settings.REFRESH_TOKEN_EXPIRATION)
    
    # Set access token cookie
    response.set_cookie(
        key="accessToken",
        value=access_token,
        max_age=int(jwt_expires.total_seconds()),
        path="/",
        httponly=True,
        secure=settings.is_production(),
        samesite="strict"
    )
    
    # Set refresh token cookie
    response.set_cookie(
        key="refreshToken",
        value=refresh_token,
        max_age=int(refresh_expires.total_seconds()),
        path="/",
        httponly=True,
        secure=settings.is_production(),
        samesite="strict"
    )
    
    return LoginResponse(
        accessToken=access_token,
        refreshToken=refresh_token,
        user=result["user"]
    )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(
    request: Request,
    db: Session = Depends(get_db),
    response: Response = None
):
    """
    Refresh access token using refresh token from cookie.
    """
    refresh_token = request.cookies.get("refreshToken")
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token not found")
    
    result = AuthService.refresh(db, refresh_token)
    
    if not result:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # Set new access token cookie
    access_token = result["accessToken"]
    jwt_expires = AuthService._parse_expiration(settings.JWT_EXPIRATION)
    
    response.set_cookie(
        key="accessToken",
        value=access_token,
        max_age=int(jwt_expires.total_seconds()),
        path="/",
        httponly=True,
        secure=settings.is_production(),
        samesite="strict"
    )
    
    return RefreshResponse(accessToken=access_token)


@router.post("/logout")
async def logout(
    request: Request,
    db: Session = Depends(get_db),
    response: Response = None
):
    """
    Logout by removing refresh token and clearing cookies.
    """
    refresh_token = request.cookies.get("refreshToken")
    
    if refresh_token:
        AuthService.logout(db, refresh_token)
    
    # Clear cookies
    response.delete_cookie(key="accessToken", path="/")
    response.delete_cookie(key="refreshToken", path="/")
    
    return {"message": "Logged out successfully"}


@router.get("/auth")
async def validate_auth(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Validate if the user is authenticated using refresh token.
    
    This endpoint is used by Nginx auth_request to protect Node-RED.
    Returns HTTP 200 if valid, HTTP 401 if invalid (Nginx depends on status code).
    """
    from app.models.user import User
    
    # Step 1: Read refreshToken cookie
    refresh_token = request.cookies.get("refreshToken")
    
    # Step 2: If cookie is missing → return 401
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token not found")
    
    # Step 3: Validate the refresh token
    payload = AuthService.verify_refresh_token(refresh_token)
    
    # Step 4: If token is invalid → return 401
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # Step 5: Extract user id from payload (sub)
    user_id = payload.get("sub")
    
    # Step 6: Query database to get the user
    user = db.query(User).filter(User.id == int(user_id)).first()
    
    # Step 7: Validate user exists
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Step 8: Validate that user.refresh_token matches the cookie
    if user.refresh_token != refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token mismatch")
    
    # Step 9: If everything is valid → return 200
    return {"authenticated": True}


@router.get("/admin")
async def admin_check(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Check if the authenticated user has admin role.
    
    Returns HTTP 200 if user is admin, HTTP 403 if not admin or not authenticated.
    Useful for Nginx auth_request to protect admin-only routes.
    """
    from app.models.user import User
    
    # Step 1: Read refreshToken cookie
    refresh_token = request.cookies.get("refreshToken")
    
    # Step 2: If cookie is missing → return 403
    if not refresh_token:
        raise HTTPException(status_code=403, detail="Refresh token not found")
    
    # Step 3: Validate the refresh token
    payload = AuthService.verify_refresh_token(refresh_token)
    
    # Step 4: If token is invalid → return 403
    if not payload:
        raise HTTPException(status_code=403, detail="Invalid refresh token")
    
    # Step 5: Extract user id from payload (sub)
    user_id = payload.get("sub")
    
    # Step 6: Query database to get the user
    user = db.query(User).filter(User.id == int(user_id)).first()
    
    # Step 7: Validate user exists
    if not user:
        raise HTTPException(status_code=403, detail="User not found")
    
    # Step 8: Validate that user.refresh_token matches the cookie
    if user.refresh_token != refresh_token:
        raise HTTPException(status_code=403, detail="Refresh token mismatch")
    
    # Step 9: Check if user has admin role
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Step 10: If user is admin → return 200
    return {"authenticated": True, "role": "admin"}
