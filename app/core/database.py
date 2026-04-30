from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create SQLite database engine
engine = create_engine(
    f"sqlite:///{settings.DB_PATH}",
    connect_args={"check_same_thread": False}  # Needed for SQLite
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables and run migrations if needed."""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Run migrations to add missing columns
    with engine.connect() as conn:
        # Check if role column exists in users table
        result = conn.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result.fetchall()]
        
        # Add role column if it doesn't exist
        if 'role' not in columns:
            print("🔄 Adding 'role' column to users table...")
            conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(50) DEFAULT 'analista'"))
            conn.commit()
            print("✅ Migration completed: 'role' column added")
        
        # Set default role for existing users without role
        conn.execute(text("UPDATE users SET role = 'analista' WHERE role IS NULL"))
        conn.commit()
