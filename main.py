from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings, validate_settings
from app.core.database import init_db
from app.models.user import User
from app.services.auth_service import AuthService
from sqlalchemy.orm import Session
from app.core.database import SessionLocal

# Validate environment variables on startup
validate_settings()

# Create FastAPI application
app = FastAPI(
    title="Auth API",
    description="Authentication API with JWT and Refresh Tokens",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Create database tables and default user on startup."""
    # Initialize database
    init_db()
    
    # Create default user if it doesn't exist
    db: Session = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.username == "admin").first()
        if not existing_user:
            default_user = User(
                name="Administrator",
                username="admin",
                password=AuthService.get_password_hash("123456")
            )
            db.add(default_user)
            db.commit()
            print("✅ Default user created: username=admin, password=123456")
        else:
            print("ℹ️  Default user already exists")
    finally:
        db.close()


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Auth API is running"}


# Include routers
from app.routers import auth_router
app.include_router(auth_router)


if __name__ == "__main__":
    import uvicorn
    print(f"🚀 Starting server on port {settings.PORT}")
    print(f"📝 Default user: username=admin, password=123456")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.NODE_ENV == "development"
    )
