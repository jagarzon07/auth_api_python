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
    """Create database tables and default users on startup."""
    # Initialize database
    init_db()
    
    # Create default users if they don't exist
    db: Session = SessionLocal()
    try:
        # Create admin user
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if not existing_admin:
            admin_user = User(
                name="Administrator",
                username="admin",
                password=AuthService.get_password_hash("123456"),
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            print("✅ Admin user created: username=admin, password=123456, role=admin")
        else:
            print("ℹ️  Admin user already exists")
        
        # Create analyst user
        existing_analyst = db.query(User).filter(User.username == "analista").first()
        if not existing_analyst:
            analyst_user = User(
                name="Analista",
                username="analista",
                password=AuthService.get_password_hash("123456"),
                role="analista"
            )
            db.add(analyst_user)
            db.commit()
            print("✅ Analyst user created: username=analista, password=123456, role=analista")
        else:
            print("ℹ️  Analyst user already exists")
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
    print(f"📝 Default users:")
    print(f"   - Admin: username=admin, password=123456, role=admin")
    print(f"   - Analyst: username=analista, password=123456, role=analista")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.NODE_ENV == "development"
    )
