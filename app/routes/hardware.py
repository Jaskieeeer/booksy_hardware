from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status
from pydantic import BaseModel
from sqlalchemy import update
from sqlmodel import Session, select

from app.db import get_db
from app.models import Hardware, User
from app.security import get_current_admin, get_current_user

router = APIRouter(prefix="/api/hardware", tags=["hardware"])

SORTABLE_FIELDS = {"name", "brand", "purchase_date", "status"}


class HardwareCreate(BaseModel):
    name: str
    brand: str
    purchase_date: date | None = None


class RepairStatusUpdate(BaseModel):
    to: Literal["Repair", "Available"]


@router.get("", response_model=list[Hardware], dependencies=[Depends(get_current_user)])
def list_hardware(
    status: str | None = None,
    sort: str | None = None,
    order: str = "asc",
    db: Session = Depends(get_db),
) -> list[Hardware]:
    query = select(Hardware)

    if status is not None:
        query = query.where(Hardware.status == status)

    if sort is not None:
        if sort not in SORTABLE_FIELDS:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid sort field: {sort!r}",
            )
        if order not in ("asc", "desc"):
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid order: {order!r}",
            )
        column = getattr(Hardware, sort)
        query = query.order_by(column.desc() if order == "desc" else column.asc())

    return db.exec(query).all()


@router.get(
    "/{hardware_id}", response_model=Hardware, dependencies=[Depends(get_current_user)]
)
def get_hardware(hardware_id: int, db: Session = Depends(get_db)) -> Hardware:
    item = db.get(Hardware, hardware_id)
    if item is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Hardware not found"
        )
    return item


@router.post(
    "",
    response_model=Hardware,
    status_code=http_status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_admin)],
)
def create_hardware(payload: HardwareCreate, db: Session = Depends(get_db)) -> Hardware:
    if payload.purchase_date is not None and payload.purchase_date > date.today():
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="purchase_date cannot be in the future",
        )

    item = Hardware(
        name=payload.name,
        brand=payload.brand,
        purchase_date=payload.purchase_date,
        status="Available",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post(
    "/{hardware_id}/repair",
    response_model=Hardware,
    dependencies=[Depends(get_current_admin)],
)
def set_repair_status(
    hardware_id: int, payload: RepairStatusUpdate, db: Session = Depends(get_db)
) -> Hardware:
    item = db.get(Hardware, hardware_id)
    if item is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Hardware not found"
        )

    if item.status == "In Use":
        item.assigned_to = None

    item.status = payload.to
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post("/{hardware_id}/rent", response_model=Hardware)
def rent_hardware(
    hardware_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Hardware:
    item = db.get(Hardware, hardware_id)
    if item is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Hardware not found"
        )

    result = db.exec(
        update(Hardware)
        .where(Hardware.id == hardware_id, Hardware.status == "Available")
        .values(status="In Use", assigned_to=user.email)
    )
    if result.rowcount == 0:
        # Either it was never Available, or someone else's rent won the race.
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="Hardware is not Available",
        )

    db.commit()
    db.refresh(item)
    return item


@router.post("/{hardware_id}/return", response_model=Hardware)
def return_hardware(
    hardware_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Hardware:
    item = db.get(Hardware, hardware_id)
    if item is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Hardware not found"
        )
    if item.status != "In Use":
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="Hardware is not In Use",
        )
    if item.assigned_to != user.email and not user.is_admin:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="Only the assigned user or an admin can return this hardware",
        )

    result = db.exec(
        update(Hardware)
        .where(Hardware.id == hardware_id, Hardware.status == "In Use")
        .values(status="Available", assigned_to=None)
    )
    if result.rowcount == 0:
        # Passed both pre-checks but lost a race to another return/repair
        # dispatch between the read and this write.
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="Hardware is not In Use",
        )

    db.commit()
    db.refresh(item)
    return item


@router.delete(
    "/{hardware_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_current_admin)],
)
def delete_hardware(hardware_id: int, db: Session = Depends(get_db)) -> None:
    item = db.get(Hardware, hardware_id)
    if item is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Hardware not found"
        )
    if item.status == "In Use":
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="Cannot delete hardware that is currently in use",
        )
    db.delete(item)
    db.commit()
