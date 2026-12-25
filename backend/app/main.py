from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.api import courses
from app.database import engine
from app.errors import BusinessError
from app.api.auth import router
from app.api.courses import router as courses_router
from app.api.documents import router as documents_router
from app.api.note import router as note_router
from app.api.aichat import router as ai_router
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
    yield
    await engine.dispose()

app = FastAPI(title="xuexi", lifespan=lifespan)

@app.exception_handler(BusinessError)
async def handle_error(request: Request, error: BusinessError):
    headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
    return JSONResponse({"detail": error.detail}, status_code=error.status_code, headers=headers)

app.include_router(router, prefix="/api")
app.include_router(courses_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(note_router, prefix="/api")
app.include_router(ai_router, prefix="/api")