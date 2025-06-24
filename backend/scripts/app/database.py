## Database connection and metadata setup for a SQLAlchemy application.

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData

load_dotenv()  # loads .env

DATABASE_URL = os.getenv("DATABASE_URL")
IMAGE_ROOT   = os.getenv("IMAGE_ROOT")

engine   = create_engine(DATABASE_URL, echo=True)
metadata = MetaData()
