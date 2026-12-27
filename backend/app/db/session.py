"""
Filename: session.py
Purpose: Database session management - creates and manages PostgreSQL database connections
         using SQLAlchemy. Provides a dependency injection function for FastAPI routes.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# create_engine: Creates a connection pool to PostgreSQL database
# This manages multiple connections efficiently, reusing them instead of creating new ones
# echo=True: Logs all SQL queries to console (set to False in production)
engine = create_engine(settings.database_url, echo=True)

# sessionmaker: Factory that creates database sessions (transactions)
# autocommit=False: Changes require explicit commit
# autoflush=False: Changes are not automatically flushed to DB before queries
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Dependency injection function for FastAPI routes.
    Creates a new database session for each request and closes it when done.
    Usage: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
