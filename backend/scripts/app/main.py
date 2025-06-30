# Project: CSEE Search API

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.db.database import engine, metadata, IMAGE_ROOT
from app.api.routers.definitions import router as def_router
from app.api.routers.images import router as img_router
from app.api.routers.users import router as user_router
from app.api.routers.auth import router as auth_router

app = FastAPI(title="CSEE Search API", version="1.0.0")

# create tables
metadata.create_all(engine)

# mount static images
app.mount("/images", StaticFiles(directory=IMAGE_ROOT), name="images")

# include routers
app.include_router(def_router)
app.include_router(img_router)
app.include_router(user_router)
app.include_router(auth_router)