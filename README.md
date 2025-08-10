# ⚽ ParlayBot

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?logo=telegram)](https://core.telegram.org/bots)
[![API-Football](https://img.shields.io/badge/API-Football-orange)](https://www.api-football.com/)
[![License](https://img.shields.io/badge/License-MIT-green)](#-lisensi)

**ParlayBot** adalah bot Telegram untuk penggemar sepak bola yang menyediakan:
- Detail pertandingan langsung (live score & odds)
- Jadwal pertandingan dalam 3 hari ke depan
- Rekomendasi parlay betting berdasarkan performa tim

Bot ini menggunakan **API-Football** sebagai sumber data dan format Markdown + tombol inline untuk tampilan yang mudah digunakan.

---

## ✨ Fitur

- **Live Matches** – Lihat pertandingan yang sedang berlangsung dengan skor dan odds real-time.  
- **Upcoming Matches** – Lihat pertandingan yang akan berlangsung dalam 3 hari ke depan lengkap dengan odds.  
- **Parlay Suggestions** – Rekomendasi hingga 3 tim untuk parlay bet berdasarkan form terbaru.  
- **User-Friendly Interface** – Navigasi mudah dengan tombol inline dan format pesan yang rapi.

---

## 📦 Instalasi & Setup

### 1️⃣ Clone Repository
```bash
git clone https://github.com/username/parlaybot.git
cd parlaybot
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Dapatkan API Key
- Daftar di [API-Football](https://www.api-football.com/) untuk mendapatkan **API_FOOTBALL_KEY**.
- Buat bot di [@BotFather](https://t.me/BotFather) untuk mendapatkan **TELEGRAM_TOKEN**.

### 4️⃣ Konfigurasi
#### Opsi A – Menggunakan `.env` (Direkomendasikan)
Buat file `.env` di root folder:
```env
API_FOOTBALL_KEY=your_api_football_key
TELEGRAM_TOKEN=your_telegram_bot_token
```

#### Opsi B – Mengubah `config.py`
Edit `config.py`:
```python
API_FOOTBALL_KEY = "your_api_football_key"
TELEGRAM_TOKEN = "your_telegram_bot_token"
```

---

## ▶️ Menjalankan Bot
```bash
python main.py
```

---

## 📂 Struktur Proyek

```
parlay_bot/
├── main.py            # Entry point bot
├── api_handler.py     # Handler untuk API-Football
├── bot_handler.py     # Handler untuk Telegram bot
├── utils.py           # Utility & helper functions
├── config.py          # Konfigurasi API key & token
├── requirements.txt   # Daftar dependencies
├── README.md
└── .env               # Environment variables (opsional)
```

---

## 📝 Catatan
- **Batasan API** – Paket gratis API-Football memiliki batas request harian.  
- **Pengembangan** – Anda bisa menambah fitur di `utils.py` atau `bot_handler.py`.

---

## 📜 Lisensi
MIT License – Silakan gunakan dan modifikasi untuk keperluan pribadi maupun komersial.
