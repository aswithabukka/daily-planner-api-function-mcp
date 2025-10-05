"""
Database models for tasks using SQLAlchemy
"""
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class Task(Base):
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String, nullable=False)
    due_date = Column(String, nullable=True)  # Store as ISO string for simplicity
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'due_date': self.due_date,
            'completed': self.completed,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Database setup
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'tasks.db')
engine = create_engine(f'sqlite:///{DB_PATH}')
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Initialize the database"""
    Base.metadata.create_all(engine)

def get_db():
    """Get a database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # Don't close here, let caller manage

def close_db(db):
    """Close database session"""
    db.close()
