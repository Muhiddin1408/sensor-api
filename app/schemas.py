from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class SensorDataIn(BaseModel):
    """Qurilmadan POST bo'lib keladigan ma'lumot.

    Gas qiymatlari ba'zida None bo'lib kelishi mumkin (masalan,
    gas_co_ppm=None), shuning uchun ularning hammasi Optional.
    """

    device_id: str
    room: str
    status: str

    temperature: Optional[float] = None
    humidity: Optional[float] = None

    gas_co_ppm: Optional[float] = None
    gas_lpg_ppm: Optional[float] = None
    gas_smoke_ppm: Optional[float] = None

    alarm: bool = False
    sht_ok: bool = True
    mq2_ok: bool = True

    rssi: Optional[int] = None
    uptime_s: Optional[int] = None


class SensorDataOut(SensorDataIn):
    """GET so'rovlarga qaytariladigan ma'lumot (id va vaqt bilan)."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeviceInfo(BaseModel):
    """Qurilmalar ro'yxati uchun qisqa ma'lumot."""

    device_id: str
    room: str
    last_seen: datetime
    readings_count: int


class StatsOut(BaseModel):
    """Bir qurilma bo'yicha statistika."""

    device_id: str
    readings_count: int
    period_from: Optional[datetime] = None
    period_to: Optional[datetime] = None

    temperature_avg: Optional[float] = None
    temperature_min: Optional[float] = None
    temperature_max: Optional[float] = None

    humidity_avg: Optional[float] = None
    humidity_min: Optional[float] = None
    humidity_max: Optional[float] = None

    gas_lpg_avg: Optional[float] = None
    gas_lpg_max: Optional[float] = None

    gas_smoke_avg: Optional[float] = None
    gas_smoke_max: Optional[float] = None

    gas_co_avg: Optional[float] = None
    gas_co_max: Optional[float] = None

    alarms_count: int = 0
