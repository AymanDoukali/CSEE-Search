# Project: CSEE Search API

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import engine, metadata, IMAGE_ROOT
from app.routers.definitions import router as def_router
from app.routers.images import router as img_router

app = FastAPI(title="CSEE Search API")

# create tables
metadata.create_all(engine)

# mount static images
app.mount("/images", StaticFiles(directory=IMAGE_ROOT), name="images")

# include routers
app.include_router(def_router)
app.include_router(img_router)
