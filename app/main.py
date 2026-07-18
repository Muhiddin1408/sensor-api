import time
from datetime import datetime
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import engine, get_db


def _init_db(retries: int = 10, delay: float = 2.0) -> None:
    """Jadvallarni yaratish. PostgreSQL konteyneri hali tayyor bo'lmasligi
    mumkin, shuning uchun bir necha marta urinib ko'ramiz."""
    for attempt in range(1, retries + 1):
        try:
            models.Base.metadata.create_all(bind=engine)
            return
        except OperationalError:
            if attempt == retries:
                raise
            print(f"DB tayyor emas, qayta urinish {attempt}/{retries}...")
            time.sleep(delay)


_init_db()

app = FastAPI(
    title="Bog'cha Sensor API",
    description=(
        "Xonalardagi sensorlardan (harorat, namlik, gaz) kelayotgan "
        "ma'lumotlarni saqlaydi va boshqa serverlar GET orqali olishi "
        "uchun API taqdim etadi."
    ),
    version="1.0.0",
)

# Boshqa serverlar/frontendlar bemalol so'rov yubora olishi uchun CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# POST — qurilmadan ma'lumot qabul qilish
# ---------------------------------------------------------------------------
@app.post("/api/sensor", tags=["Sensor"])
async def receive_sensor(data: schemas.SensorDataIn, db: Session = Depends(get_db)):
    """Qurilma (ESP32 va h.k.) shu endpointga POST qiladi. Ma'lumot bazaga yoziladi."""
    reading = crud.create_reading(db, data)
    return {
        "status": "ok",
        "message": "Data received",
        "id": reading.id,
        "created_at": reading.created_at,
    }


# ---------------------------------------------------------------------------
# GET — boshqa serverlar uchun ma'lumot olish endpointlari
# ---------------------------------------------------------------------------
@app.get("/api/sensors/latest", response_model=List[schemas.SensorDataOut], tags=["Sensor"])
async def latest_all(db: Session = Depends(get_db)):
    """Har bir qurilmaning ENG OXIRGI o'lchovi (hozirgi holat)."""
    return crud.get_latest_all_devices(db)


@app.get(
    "/api/sensors/{device_id}/latest",
    response_model=schemas.SensorDataOut,
    tags=["Sensor"],
)
async def latest_one(device_id: str, db: Session = Depends(get_db)):
    """Bitta qurilmaning eng oxirgi o'lchovi."""
    reading = crud.get_latest_for_device(db, device_id)
    if reading is None:
        raise HTTPException(status_code=404, detail="Bunday qurilma topilmadi")
    return reading


@app.get("/api/sensors/history", tags=["Sensor"])
async def history(
    device_id: Optional[str] = Query(None, description="Qurilma ID (masalan: bogcha-01)"),
    room: Optional[str] = Query(None, description="Xona nomi bo'yicha filtr"),
    alarm: Optional[bool] = Query(None, description="Faqat alarm=true/false yozuvlar"),
    date_from: Optional[datetime] = Query(None, description="Boshlanish vaqti (ISO: 2026-07-18T00:00:00)"),
    date_to: Optional[datetime] = Query(None, description="Tugash vaqti (ISO)"),
    limit: int = Query(100, ge=1, le=1000, description="Nechta yozuv (max 1000)"),
    offset: int = Query(0, ge=0, description="Sahifalash uchun"),
    db: Session = Depends(get_db),
):
    """Tarixiy ma'lumotlar — filtrlar va sahifalash bilan. Eng yangisi birinchi."""
    total, items = crud.get_readings(
        db,
        device_id=device_id,
        room=room,
        alarm=alarm,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [schemas.SensorDataOut.model_validate(i) for i in items],
    }


@app.get("/api/sensors/alarms", tags=["Sensor"])
async def alarms(
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Faqat alarm bo'lgan yozuvlar (xavfsizlik monitoringi uchun)."""
    total, items = crud.get_readings(db, alarm=True, limit=limit)
    return {
        "total": total,
        "items": [schemas.SensorDataOut.model_validate(i) for i in items],
    }


@app.get("/api/devices", response_model=List[schemas.DeviceInfo], tags=["Devices"])
async def devices(db: Session = Depends(get_db)):
    """Bazadagi barcha qurilmalar ro'yxati (oxirgi ko'rilgan vaqti bilan)."""
    rows = crud.get_devices(db)
    return [
        schemas.DeviceInfo(
            device_id=r.device_id,
            room=r.room,
            last_seen=r.last_seen,
            readings_count=r.readings_count,
        )
        for r in rows
    ]


@app.get(
    "/api/sensors/{device_id}/stats",
    response_model=schemas.StatsOut,
    tags=["Sensor"],
)
async def stats(
    device_id: str,
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
):
    """Bir qurilma bo'yicha o'rtacha / min / max statistika."""
    result = crud.get_stats(db, device_id, date_from, date_to)
    if result.readings_count == 0:
        raise HTTPException(status_code=404, detail="Bu qurilma uchun ma'lumot yo'q")
    return result


@app.get("/health", tags=["System"])
async def health():
    """Server ishlayotganini tekshirish uchun."""
    return {"status": "ok"}
