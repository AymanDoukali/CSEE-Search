## Database connection and metadata setup for a SQLAlchemy application.

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker

load_dotenv()  # loads .env

DATABASE_URL = os.getenv("DATABASE_URL")
IMAGE_ROOT   = os.getenv("IMAGE_ROOT")
LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../src/Learning")

engine   = create_engine(DATABASE_URL, echo=True)
metadata = MetaData()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 2. Define get_db as a generator dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()