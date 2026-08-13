import os
import sys
from contextlib import asynccontextmanager

# Dev-machine opt-in only — not something deployment or other developers
# need. Must run before any SSL context is created (e.g. by search.py's
# Gemini client) — routes Python's TLS verification through the OS trust
# store instead of the certifi package's static bundle, so a locally-injected
# root (corporate proxy, antivirus HTTPS scanning, etc. — e.g. Norton's
# scanning root on this machine) is trusted like every other app on the
# machine already trusts it, not just certifi's public list.
if os.getenv("DEV_USE_SYSTEM_CERTS"):
    import truststore

    truststore.inject_into_ssl()

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, SQLModel, select

from app.db import engine
from app import models  # noqa: F401  (registers models on SQLModel.metadata)
from app.models import User
from app.routes.auth import router as auth_router
from app.routes.hardware import router as hardware_router
from app.routes.health import router as health_router
from app.routes.me import router as me_router
from app.routes.search import router as search_router
from app.routes.users import router as users_router
from app.security import hash_password

# Vite's default dev port is 5173; if that's taken it auto-increments
# (5174, 5175, ...) unless strictPort is set, so match the whole range.
VITE_DEV_ORIGIN_REGEX = r"^http://(localhost|127\.0\.0\.1):517\d$"

DIST_DIR = Path(__file__).resolve().parent.parent / "web" / "dist"


def _seed_admin_if_empty() -> None:
    with Session(engine) as session:
        if session.exec(select(User)).first() is not None:
            return

        admin_email = os.environ.get("ADMIN_EMAIL")
        admin_password = os.environ.get("ADMIN_PASSWORD")
        if not admin_email or not admin_password:
            print(
                "WARNING: users table is empty and ADMIN_EMAIL/ADMIN_PASSWORD "
                "are not set — no admin account was seeded.",
                file=sys.stderr,
            )
            return

        session.add(
            User(
                email=admin_email,
                password_hash=hash_password(admin_password),
                is_admin=True,
            )
        )
        session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    _seed_admin_if_empty()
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

    app.include_router(auth_router)
    app.include_router(hardware_router)
    app.include_router(health_router)
    app.include_router(me_router)
    app.include_router(search_router)
    app.include_router(users_router)

    # Routes match in registration order, so this SPA catch-all is registered
    # after every /api/* router above — otherwise it would swallow /api/health
    # and return HTML instead of JSON. Guarded on DIST_DIR existing so local
    # dev without a frontend build doesn't crash on startup.
    if DIST_DIR.is_dir():
        app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")

        @app.get("/{full_path:path}")
        async def spa(full_path: str):
            candidate = (DIST_DIR / full_path).resolve()
            if full_path and candidate.is_file() and candidate.is_relative_to(DIST_DIR.resolve()):
                return FileResponse(candidate)
            return FileResponse(DIST_DIR / "index.html")

    return app


app = create_app()
