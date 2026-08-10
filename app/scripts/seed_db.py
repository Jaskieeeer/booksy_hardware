import json
from datetime import date
from pathlib import Path

from sqlmodel import Session, SQLModel

from app.db import engine
from app.models import Hardware  # noqa: F401  (registers table on metadata)

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed.json"


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def seed() -> int:
    SQLModel.metadata.create_all(engine)
    items = json.loads(SEED_PATH.read_text())

    count = 0
    with Session(engine) as session:
        for item in items:
            session.add(
                Hardware(
                    legacy_id=item.get("id"),
                    name=item.get("name"),
                    brand=item.get("brand"),
                    purchase_date=parse_date(item.get("purchaseDate")),
                    status=item.get("status"),
                    notes=item.get("notes"),
                    history=item.get("history"),
                    assigned_to=item.get("assignedTo"),
                )
            )
            count += 1
        session.commit()
    return count


if __name__ == "__main__":
    inserted = seed()
    print(f"Inserted {inserted} hardware rows.")
