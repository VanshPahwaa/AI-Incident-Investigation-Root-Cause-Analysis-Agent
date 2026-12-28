from dotenv import load_dotenv
load_dotenv()
from requests.sessions import preferred_clock
import pydantic_core
import logging
import fastapi
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.exceptions import AppError
from app.routes import cicd_routes, user_routes

logger = logging.getLogger(__name__)


app = fastapi.FastAPI(
    title="My Backend Api",
    description="leaning fast api",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://ai-rca-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    user_routes.router,
    prefix="/users",
    tags=["Users"]
)

app.include_router(
    cicd_routes.router,
    prefix="/cicd",
    tags=["CI/CD"]
)


@app.exception_handler(AppError)
async def app_error_handler(request: fastapi.Request, exc: AppError):
    if not exc.expose or exc.status_code >= 500:
        logger.exception("Internal error: %s", exc.message)
        return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(Exception)
async def unhandled_error_handler(request: fastapi.Request, exc: Exception):
    logger.exception("Unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})



