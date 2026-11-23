from pathlib import Path

import sqlalchemy.orm
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

DB_PATH = Path(__file__).resolve().parent.parent / "app.db"

engine = create_engine(f"sqlite:///{DB_PATH}")
SessionLocal = sqlalchemy.orm.sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db(): 
    db = SessionLocal()
    
    try: 
        yield db
    finally: 
        db.close()