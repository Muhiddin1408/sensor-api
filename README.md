# Bog'cha Sensor API

Xonalardagi sensorlardan (harorat, namlik, LPG/tutun/CO gaz) kelayotgan ma'lumotlarni SQLite bazasiga saqlaydi va boshqa serverlar GET so'rovlar orqali olishi uchun to'liq API taqdim etadi.

## O'rnatish

```bash
pip install -r requirements.txt
```

## Docker orqali ishga tushirish (PostgreSQL bilan) — tavsiya etiladi

Serverda faqat Docker va Docker Compose bo'lishi kifoya:

```bash
# 1. Sozlamalar faylini tayyorlash (parolni o'zgartiring!)
cp .env.example .env

# 2. Ishga tushirish (API + PostgreSQL)
docker compose up -d --build
```

- API: **http://SERVER_IP:8000/docs**
- PostgreSQL ma'lumotlari `pgdata` volumeda saqlanadi (konteyner o'chsa ham yo'qolmaydi).
- Jadvallar avtomatik yaratiladi.

Foydali buyruqlar:
```bash
docker compose logs -f api     # loglarni ko'rish
docker compose ps              # holat
docker compose down            # to'xtatish
docker compose down -v         # to'xtatish + bazani o'chirish
```

## Lokal ishga tushirish (Docker'siz, SQLite bilan)

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

`DATABASE_URL` berilmasa, avtomatik `sensors.db` (SQLite) ishlatiladi.
PostgreSQL uchun: `export DATABASE_URL=postgresql://user:pass@host:5432/dbname`

Boshqa serverlar ham ko'ra olishi uchun `--host 0.0.0.0` muhim.

Avtomatik hujjatlar: **http://localhost:8000/docs** (Swagger UI — shu yerdan hamma endpointni sinab ko'rish mumkin).

Baza fayli avtomatik yaratiladi: `sensors.db`

## Test

```bash
python test_api.py
```

## Endpointlar

### POST (qurilma yuboradi)

| Endpoint | Tavsif |
|---|---|
| `POST /api/sensor` | Qurilmadan ma'lumot qabul qiladi va bazaga yozadi |

Misol body:
```json
{
  "device_id": "bogcha-01",
  "room": "1-guruh xonasi",
  "status": "ok",
  "gas_co_ppm": null,
  "temperature": 24.9,
  "humidity": 38.7,
  "gas_lpg_ppm": 13.9,
  "gas_smoke_ppm": 40.9,
  "alarm": false,
  "sht_ok": true,
  "mq2_ok": true,
  "rssi": -58,
  "uptime_s": 1520
}
```

### GET (boshqa server so'raydi)

| Endpoint | Tavsif |
|---|---|
| `GET /api/sensors/latest` | Har bir qurilmaning eng oxirgi o'lchovi (hozirgi holat) |
| `GET /api/sensors/{device_id}/latest` | Bitta qurilmaning oxirgi o'lchovi |
| `GET /api/sensors/history` | Tarixiy ma'lumotlar (filtrlar bilan) |
| `GET /api/sensors/alarms` | Faqat alarm bo'lgan yozuvlar |
| `GET /api/sensors/{device_id}/stats` | O'rtacha / min / max statistika |
| `GET /api/devices` | Barcha qurilmalar ro'yxati |
| `GET /health` | Server ishlayaptimi tekshirish |

### History filtrlari

```
GET /api/sensors/history?device_id=bogcha-01&limit=50
GET /api/sensors/history?room=1-guruh xonasi
GET /api/sensors/history?alarm=true
GET /api/sensors/history?date_from=2026-07-18T00:00:00&date_to=2026-07-19T00:00:00
GET /api/sensors/history?limit=100&offset=100   # sahifalash
```

### Boshqa serverdan so'rash misoli (Python)

```python
import requests

r = requests.get("http://SERVER_IP:8000/api/sensors/latest")
for reading in r.json():
    print(reading["room"], reading["temperature"], "°C, alarm:", reading["alarm"])
```

## Proyekt tuzilishi

```
sensor-api/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI ilova va endpointlar
│   ├── database.py    # SQLite ulanish sozlamalari
│   ├── models.py      # SQLAlchemy jadval modeli
│   ├── schemas.py     # Pydantic validatsiya sxemalari
│   └── crud.py        # Baza bilan ishlash funksiyalari
├── requirements.txt
├── test_api.py        # Tez tekshirish skripti
└── README.md
```

## Eslatmalar

- Eski kodingizda `gas_co_ppm` ikki marta e'lon qilingan edi va gaz maydonlari majburiy edi — sensor `None` yuborsa xato berardi. Bu yerda hamma gaz maydonlari `Optional` qilingan.
- Har bir yozuvga server o'zi `created_at` (UTC vaqt) qo'shadi.
- Katta hajmga o'ssa, `database.py` dagi URL ni PostgreSQL ga almashtirish kifoya.
