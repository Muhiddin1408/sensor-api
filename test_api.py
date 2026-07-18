"""API ni tezda tekshirish uchun test skript.

Ishlatish: server ishlamay turgan holda ham ishlaydi (TestClient orqali):
    python test_api.py
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# 1. Qurilmadan kelgan ma'lumotni simulyatsiya qilamiz
sample = {
    "device_id": "bogcha-01",
    "room": "1-guruh xonasi",
    "status": "ok",
    "gas_co_ppm": None,
    "temperature": 24.9,
    "humidity": 38.7,
    "gas_lpg_ppm": 13.9,
    "gas_smoke_ppm": 40.9,
    "alarm": False,
    "sht_ok": True,
    "mq2_ok": True,
    "rssi": -58,
    "uptime_s": 1520,
}

r = client.post("/api/sensor", json=sample)
print("POST /api/sensor ->", r.status_code, r.json())

# Ikkinchi qurilma + alarm holati
sample2 = dict(sample, device_id="bogcha-02", room="2-guruh xonasi",
               gas_smoke_ppm=250.0, alarm=True)
client.post("/api/sensor", json=sample2)

# 2. GET endpointlarni tekshiramiz
for url in [
    "/api/sensors/latest",
    "/api/sensors/bogcha-01/latest",
    "/api/sensors/history?device_id=bogcha-01&limit=5",
    "/api/sensors/alarms",
    "/api/devices",
    "/api/sensors/bogcha-01/stats",
]:
    r = client.get(url)
    print(f"\nGET {url} -> {r.status_code}")
    print(r.json())
