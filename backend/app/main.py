# Project: CSEE Search API
import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.exception_handlers import http_exception_handler as default_http_exception_handler

from app.db.database import engine, metadata, IMAGE_ROOT, LEARNING_MODULES_ROOT
from app.api.routers.definitions import router as def_router
from app.api.routers.images import router as img_router
from app.api.routers.users import router as user_router
from app.api.routers.auth import router as auth_router
from app.api.routers.module import router as module_router
from app.api.routers.progress import router as progress_router
from app.api.routers.assignments import router as assignment_router
from app.api.routers.metiers import router as metier_router

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="CSEE Search API", version="1.0.0",
              swagger_ui_parameters={"requestCredentials": "include"})


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


origins = os.getenv("ALLOWED_ORIGINS", "").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,           # if you’re using cookies/auth
    allow_methods=["*"],              # OPTIONS, GET, POST, PUT, etc.
    allow_headers=["*"],              # Content-Type, Authorization, ...
)

# create tables
metadata.create_all(engine)

# mount static images
#app.mount("/images", StaticFiles(directory=IMAGE_ROOT), name="images")
#app.mount("/files", StaticFiles(directory=LEARNING_MODULES_ROOT), name="files")

"""
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
"""    
"""
    Redirect on 401 Unauthorized, except for login endpoint or AJAX/API requests.
    Otherwise, fallback to default JSON handler.
    """
"""    if exc.status_code == status.HTTP_401_UNAUTHORIZED:
        # Prevent redirect loop: do not redirect if already on login page or if it's an API/AJAX request
        if request.url.path not in ["/auth/login", "/auth/me"] and "application/json" not in request.headers.get("accept", ""):
            return RedirectResponse(url=f"/auth/login?next={request.url.path}")
        # For failed login attempts, return JSON error
        return await default_http_exception_handler(request, exc)
    # For 403, 404, etc., render normal JSON error
    return await default_http_exception_handler(request, exc)"""

# include routers
app.include_router(def_router)
app.include_router(img_router)
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(module_router)
app.include_router(progress_router)
app.include_router(assignment_router)
app.include_router(metier_router)