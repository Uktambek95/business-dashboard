# Business Dashboard

Korxona uchun oddiy boshqaruv paneli (Flask). Foydalanuvchi autentifikatsiyasi,
vazifalar boshqaruvi, SWOT tahlili, rivojlanish yo'l xaritasi va PDF hisobot
generatsiyasi funksiyalarini o'z ichiga oladi.

## Imkoniyatlar

- Foydalanuvchi tizimga kirishi (parollar xavfsiz hash'lanadi)
- Har bir foydalanuvchi o'z vazifalarini boshqaradi (qo'shish, bajarildi belgilash, o'chirish)
- SWOT tahlili sahifasi
- Rivojlanish yo'l xaritasi
- PDF formatda hisobot yuklab olish

## Loyiha strukturasi

```
business-dashboard/
├── app.py                # Flask backend (asosiy dastur)
├── requirements.txt      # Kerakli kutubxonalar
├── .env.example          # Muhit o'zgaruvchilari namunasi
├── .gitignore
└── templates/            # HTML sahifalar
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── tasks.html
    ├── analyze.html
    ├── roadmap.html
    └── report.html
```

## O'rnatish

1. Virtual muhit yarating va faollashtiring:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

3. PDF hisobot uchun `wkhtmltopdf` o'rnating:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install wkhtmltopdf
   ```

4. Muhit o'zgaruvchilarini sozlang:
   ```bash
   cp .env.example .env
   # .env faylini tahrirlang va SECRET_KEY ni o'zgartiring
   ```

## Ishga tushirish

```bash
export SECRET_KEY="o'zingizning-maxfiy-kalitingiz"
python app.py
```

Ilova `http://127.0.0.1:5000` manzilida ochiladi.

## Dastlabki kirish ma'lumotlari

- **Login:** `admin`
- **Parol:** `admin123` (yoki `ADMIN_PASSWORD` muhit o'zgaruvchisi orqali belgilangan parol)

> ⚠️ Ishlab chiqarish (production) muhitida albatta standart parolni o'zgartiring.
