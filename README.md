# KOL Profile API

API untuk mengelola data Key Opinion Leader (KOL) dengan fitur import data, scoring, dan rekomendasi.

## Cara Menjalankan Aplikasi

### 1. Persiapan Environment

```bash
# Clone/masuk ke folder project
cd test_case_kolivo

# Buat virtual environment
python -m venv .venv

# Aktifkan virtual environment (Windows)
.\.venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Konfigurasi Database

Buat file `.env` di root folder:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/kolivo
```

Buat database di PostgreSQL:

```sql
CREATE DATABASE kolivo;
```

### 3. Jalankan Aplikasi

```bash
uvicorn main:app --reload
```

Akses:
- API: http://127.0.0.1:8000
- Swagger Docs: http://127.0.0.1:8000/docs

---

## Desain Model

### ERD (Entity Relationship Diagram)

```
┌─────────────────┐       ┌─────────────────┐
│     Profile     │       │    Snapshot     │
├─────────────────┤       ├─────────────────┤
│ id (PK)         │──────<│ id (PK)         │
│ username        │       │ profile_id (FK) │
│ platform        │       │ followers       │
│ topics (JSON)   │       │ avg_like        │
│ created_at      │       │ avg_comments    │
└─────────────────┘       │ estimated_fee   │
                          │ created_at      │
                          └─────────────────┘
```

### Penjelasan Model

| Model | Fungsi |
|-------|--------|
| **Profile** | Menyimpan data dasar KOL (username, platform, topics) |
| **Snapshot** | Menyimpan data statistik KOL pada waktu tertentu (followers, likes, comments) |

**Relasi:** Satu Profile memiliki banyak Snapshot (1:N)

Desain ini memungkinkan tracking perubahan statistik KOL dari waktu ke waktu.

---

## Alur Sistem

### 1. Extract Data dari HTML

```
HTML File → POST /profiles/extract → profiles.json
```

Endpoint ini membaca file `data/sample_social_profiles.html` dan mengekstrak data profil ke `profiles.json`.

### 2. Import Data ke Database

```
profiles.json → POST /kolivo/kols/import → Database (Profile + Snapshot)
```

**Request:**
```json
POST /kolivo/kols/import
[
  {
    "username": "@coffee.bali",
    "followers": 12034,
    "avg_likes": 350,
    "avg_comments": 20,
    "topics": ["coffee", "bali"],
    "platform": "instagram"
  }
]
```

**Logic:**
- Jika username **belum ada** → Buat Profile baru + Snapshot baru
- Jika username **sudah ada** → Tambah Snapshot baru (tracking perubahan)

**Response:**
```json
{
  "inserted_profiles": 5,
  "new_snapshots": 5,
  "updated_profiles": 0,
  "total": 5
}
```

### 3. Rekomendasi KOL dengan Scoring

```
Database → GET /kolivo/kols/recommendations → Sorted by Score
```

**Rumus Scoring:**

```
Engagement Rate (ER) = (avg_likes + 4 × avg_comments) / followers

Normalized Followers = min(1, followers / 100000)

Final Score = (ER × 0.7) + (Normalized Followers × 0.3)
```

**Request:**
```
GET /kolivo/kols/recommendations?topic=coffee&min_followers=10000&limit=5
```

**Response:**
```json
[
  {
    "username": "@coffee.bali",
    "followers": 12034,
    "avg_likes": 350,
    "avg_comments": 20,
    "engagement_rate": 0.0357,
    "score": 0.0611,
    "topics": ["coffee", "bali", "cafe"],
    "estimated_fee": 155340.0
  }
]
```

---

## Struktur Folder

```
test_case_kolivo/
├── main.py                 # Entry point aplikasi
├── requirements.txt        # Dependencies
├── .env                    # Konfigurasi environment
├── profiles.json           # Output ekstraksi HTML
│
├── database/
│   └── database.py         # Konfigurasi database
│
├── models/
│   ├── profile.py          # Model Profile
│   └── snapshot.py         # Model Snapshot
│
├── schemas/
│   ├── profile.py          # Pydantic schema untuk import
│   └── recommendation.py   # Pydantic schema untuk rekomendasi
│
├── services/
│   ├── html_parser.py      # Logic parsing HTML
│   ├── file_handler.py     # Logic file I/O
│   ├── profile_service.py  # Logic import profil
│   ├── scoring_service.py  # Logic perhitungan score
│   └── recommendation_service.py  # Logic rekomendasi
│
├── routers/
│   ├── profile.py          # Endpoint /profiles
│   └── kol.py              # Endpoint /kolivo
│
├── scripts/
│   └── extract_profiles.py # CLI script ekstraksi
│
└── data/
    └── sample_social_profiles.html  # File HTML sumber
```

---

## Endpoint API

| Method | Endpoint | Keterangan |
|--------|----------|------------|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| POST | `/profiles/extract` | Ekstrak HTML ke JSON |
| GET | `/profiles/` | Ambil semua profil dari JSON |
| POST | `/kolivo/kols/import` | Import profil ke database |
| GET | `/kolivo/kols/recommendations` | Rekomendasi KOL dengan scoring |

---

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Validation:** Pydantic
- **HTML Parser:** BeautifulSoup4