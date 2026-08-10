from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from app.db import engine
from app import models  # noqa: F401  (registers models on SQLModel.metadata)

# Vite's default dev port is 5173; if that's taken it auto-increments
# (5174, 5175, ...) unless strictPort is set, so match the whole range.
VITE_DEV_ORIGIN_REGEX = r"^http://(localhost|127\.0\.0\.1):517\d$"


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Booksy Hardware Hub", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_origin_regex=VITE_DEV_ORIGIN_REGEX,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app


app = create_app()
