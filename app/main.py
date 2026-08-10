from fastapi import FastAPI
from sqlmodel import SQLModel

from app.db import engine
from app import models  # noqa: F401  (registers models on SQLModel.metadata)


def create_app() -> FastAPI:
    app = FastAPI(title="Booksy Hardware Hub")

    @app.on_event("startup")
    def on_startup() -> None:
        SQLModel.metadata.create_all(engine)

    return app


app = create_app()
