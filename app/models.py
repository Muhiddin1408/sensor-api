from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String

from .database import Base


class SensorReading(Base):
    """Sensordan kelgan har bir o'lchov shu jadvalga yoziladi."""

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(String, index=True, nullable=False)
    room = Column(String, index=True, nullable=False)
    status = Column(String, nullable=False)

    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)

    gas_co_ppm = Column(Float, nullable=True)
    gas_lpg_ppm = Column(Float, nullable=True)
    gas_smoke_ppm = Column(Float, nullable=True)

    alarm = Column(Boolean, default=False, index=True)
    sht_ok = Column(Boolean, default=True)
    mq2_ok = Column(Boolean, default=True)

    rssi = Column(Integer, nullable=True)
    uptime_s = Column(Integer, nullable=True)

    # Server tomonidan qo'yiladigan vaqt belgisi (UTC)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), index=True
    )
