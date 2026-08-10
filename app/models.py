from datetime import date

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    is_admin: bool = False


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

    # The current renter's email, set directly by the rent/return flow —
    # not a FK, so seeding Hardware never depends on a users table existing.
    assigned_to: str | None = None
