from datetime import datetime
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from . import models, schemas


def create_reading(db: Session, data: schemas.SensorDataIn) -> models.SensorReading:
    """Yangi o'lchovni bazaga yozadi."""
    reading = models.SensorReading(**data.model_dump())
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


def get_readings(
    db: Session,
    device_id: Optional[str] = None,
    room: Optional[str] = None,
    alarm: Optional[bool] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    limit: int = 100,
    offset: int = 0,
):
    """Filtrlar bilan tarixiy ma'lumotlarni qaytaradi (eng yangisi birinchi)."""
    q = db.query(models.SensorReading)

    if device_id:
        q = q.filter(models.SensorReading.device_id == device_id)
    if room:
        q = q.filter(models.SensorReading.room == room)
    if alarm is not None:
        q = q.filter(models.SensorReading.alarm == alarm)
    if date_from:
        q = q.filter(models.SensorReading.created_at >= date_from)
    if date_to:
        q = q.filter(models.SensorReading.created_at <= date_to)

    total = q.count()
    items = (
        q.order_by(models.SensorReading.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return total, items


def get_latest_for_device(db: Session, device_id: str) -> Optional[models.SensorReading]:
    """Bitta qurilmaning eng oxirgi o'lchovi."""
    return (
        db.query(models.SensorReading)
        .filter(models.SensorReading.device_id == device_id)
        .order_by(models.SensorReading.created_at.desc())
        .first()
    )


def get_latest_all_devices(db: Session):
    """Har bir qurilmaning eng oxirgi o'lchovi (dashboard uchun qulay)."""
    # Har bir device_id uchun eng katta created_at ni topamiz
    subq = (
        db.query(
            models.SensorReading.device_id,
            func.max(models.SensorReading.id).label("max_id"),
        )
        .group_by(models.SensorReading.device_id)
        .subquery()
    )
    return (
        db.query(models.SensorReading)
        .join(subq, models.SensorReading.id == subq.c.max_id)
        .all()
    )


def get_devices(db: Session):
    """Bazadagi barcha qurilmalar ro'yxati."""
    rows = (
        db.query(
            models.SensorReading.device_id,
            models.SensorReading.room,
            func.max(models.SensorReading.created_at).label("last_seen"),
            func.count(models.SensorReading.id).label("readings_count"),
        )
        .group_by(models.SensorReading.device_id, models.SensorReading.room)
        .all()
    )
    return rows


def get_stats(
    db: Session,
    device_id: str,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
):
    """Bir qurilma bo'yicha o'rtacha/min/max statistika."""
    q = db.query(models.SensorReading).filter(
        models.SensorReading.device_id == device_id
    )
    if date_from:
        q = q.filter(models.SensorReading.created_at >= date_from)
    if date_to:
        q = q.filter(models.SensorReading.created_at <= date_to)

    agg = q.with_entities(
        func.count(models.SensorReading.id),
        func.avg(models.SensorReading.temperature),
        func.min(models.SensorReading.temperature),
        func.max(models.SensorReading.temperature),
        func.avg(models.SensorReading.humidity),
        func.min(models.SensorReading.humidity),
        func.max(models.SensorReading.humidity),
        func.avg(models.SensorReading.gas_lpg_ppm),
        func.max(models.SensorReading.gas_lpg_ppm),
        func.avg(models.SensorReading.gas_smoke_ppm),
        func.max(models.SensorReading.gas_smoke_ppm),
        func.avg(models.SensorReading.gas_co_ppm),
        func.max(models.SensorReading.gas_co_ppm),
    ).one()

    alarms = q.filter(models.SensorReading.alarm == True).count()  # noqa: E712

    def r(x):
        return round(x, 2) if x is not None else None

    return schemas.StatsOut(
        device_id=device_id,
        readings_count=agg[0],
        period_from=date_from,
        period_to=date_to,
        temperature_avg=r(agg[1]),
        temperature_min=r(agg[2]),
        temperature_max=r(agg[3]),
        humidity_avg=r(agg[4]),
        humidity_min=r(agg[5]),
        humidity_max=r(agg[6]),
        gas_lpg_avg=r(agg[7]),
        gas_lpg_max=r(agg[8]),
        gas_smoke_avg=r(agg[9]),
        gas_smoke_max=r(agg[10]),
        gas_co_avg=r(agg[11]),
        gas_co_max=r(agg[12]),
        alarms_count=alarms,
    )
