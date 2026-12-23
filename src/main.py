from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from src.database import db
from src.router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    db.close()


app = FastAPI(title="TextLab", version="2.0.0", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(RedisError)
async def redis_error(request: Request, exc: RedisError):
    return JSONResponse(status_code=503, content={"detail": "Redis unavailable"})


@app.get("/", tags=["System"])
def root():
    return {"name": "TextLab", "swagger": "/docs", "services": ["api", "redis"]}


@app.get("/health", tags=["System"])
def health():
    db.ping()
    return {"status": "ok", "redis": "ok"}
