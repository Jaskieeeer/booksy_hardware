import enum
from datetime import date

from sqlmodel import Field, Relationship, SQLModel


class Role(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    role: Role

    rentals: list["Hardware"] = Relationship(back_populates="assigned_to")


class Hardware(SQLModel, table=True):
    __tablename__ = "hardware"

    id: int | None = Field(default=None, primary_key=True)
    # Original seed `id`, preserved for traceability. Not unique — the seed
    # has two rows sharing id: 4, both of which must import without collision.
    legacy_id: int | None = Field(default=None, index=True)

    name: str
    brand: str
    purchase_date: date | None = None
    # Free-form per CLAUDE.md: seed values (including "Unknown") are stored
    # as-is, not constrained to an enum.
    status: str

    notes: str | None = None
    history: str | None = None

    # Captured on Add Device only; no backing seed field (ui-map.md Deviation 1).
    serial_number: str | None = None
    category: str | None = None

    assigned_to_id: int | None = Field(default=None, foreign_key="users.id")
    assigned_to: User | None = Relationship(back_populates="rentals")
