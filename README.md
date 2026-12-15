# FlashMart — Tugas 11 Komputasi Awan dan Terdistribusi

Proyek e-commerce sederhana dengan fitur flash sale, sebagai kelanjutan konsep Tugas 10.

## Teknologi
- Front-end: HTML, CSS, JavaScript
- Back-end: Python Flask (REST API)
- Database: SQLite
- Komunikasi: HTTP `fetch()` ke endpoint `/api/...`

## Menjalankan di komputer lokal
1. Install Python 3.10 atau lebih baru.
2. Buka terminal pada folder proyek.
3. Buat virtual environment: `python -m venv .venv`
4. Aktifkan: Windows `.\.venv\Scripts\activate` atau Linux/macOS `source .venv/bin/activate`
5. Install: `pip install -r backend/requirements.txt`
6. Jalankan: `python backend/app.py`
7. Buka `http://localhost:5000`.

Database SQLite dan data produk contoh dibuat otomatis ketika server dijalankan.

## Endpoint API
| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/health` | Memeriksa status API |
| POST | `/api/register` | Registrasi pengguna |
| POST | `/api/login` | Login pengguna |
| GET | `/api/products` | Daftar produk |
| GET | `/api/dashboard` | Ringkasan dashboard |
| POST | `/api/orders` | Membuat pesanan |
| GET | `/api/orders/<user_id>` | Riwayat pesanan |

## Catatan keamanan dan batas implementasi
Ini adalah prototipe pembelajaran. Login belum menggunakan session/JWT, belum ada payment gateway, HTTPS, rate limiting, dan proteksi CSRF. Jangan gunakan untuk transaksi atau data pelanggan sungguhan sebelum hardening keamanan dilakukan. Untuk deployment publik, gunakan reverse proxy (Nginx), Gunicorn, HTTPS, secret management, database terkelola, dan autentikasi yang benar.

## AWS EC2 (ringkasan)
Untuk praktikum hemat biaya, pilih Ubuntu Server LTS, tipe instance kecil yang memenuhi kebutuhan tugas dan kuota voucher, storage 8 GB gp3 sebagai titik awal (sesuaikan kuota/budget), serta security group hanya membuka SSH dari IP sendiri dan HTTP dari internet bila diperlukan. Periksa estimasi biaya dan voucher sebelum Launch.

## Arsitektur awal (nomor 4)
```mermaid
flowchart LR
 U["Browser pengguna"] -->|"HTTP"| EC2["Satu EC2 Linux"]
 EC2 --> FE["Front-end statis"]
 FE --> API["Flask API"]
 API --> DB[("SQLite di disk EC2")]
```

## Arsitektur usulan (nomor 5)
```mermaid
flowchart LR
 U["Browser pengguna"] --> CDN["CloudFront / CDN"]
 CDN --> ALB["Application Load Balancer"]
 ALB --> FE1["Front-end / Web EC2 AZ-A"]
 ALB --> FE2["Front-end / Web EC2 AZ-B"]
 FE1 --> API1["Back-end EC2 AZ-A"]
 FE2 --> API2["Back-end EC2 AZ-B"]
 API1 --> RDS[("RDS Multi-AZ")]
 API2 --> RDS
 API1 --> CACHE[("ElastiCache Redis")]
 API2 --> CACHE
 ASG["Auto Scaling Group"] -. "menambah/mengurangi instance" .-> API1
 ASG -.-> API2
```
Arsitektur nomor 5 merupakan rancangan konseptual untuk menjawab masalah availability, latency, dan lonjakan beban. Untuk praktikum tugas ini tidak perlu membuat seluruh layanan tambahan tersebut.


## Dependencies
python -m venv .venv
.\.venv\Scripts\activate        (Linux/macOS: source .venv/bin/activate)
pip install -r backend/requirements.txt

## Konfigurasi
Salin backend/.env.example menjadi backend/.env lalu sesuaikan nilainya.
File .env tidak ikut di-commit.
