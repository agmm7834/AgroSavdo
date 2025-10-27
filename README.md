# AgroSavdo - Dehqonlar va sotib oluvchilar uchun platforma

AgroSavdo - bu dehqonlar va sotib oluvchilar uchun mahsulot e'lonlarini joylashtirish, qidirish va baholash imkonini beruvchi veb-platforma.

## 🚀 Xususiyatlar

### Foydalanuvchi turlari
- **Dehqon**: O'z mahsulotlarini sotish uchun e'lon joylashtiradi
- **Sotib oluvchi**: Mahsulot sotib olish uchun e'lon joylashtiradi

### Asosiy funksiyalar
- ✅ Foydalanuvchi ro'yxatdan o'tish va tizimga kirish
- ✅ Profil rasmi yuklash va ko'rsatish
- ✅ Mahsulot e'lonlarini yaratish va boshqarish
- ✅ Rasm yuklash va galereya
- ✅ Qidirish va filtrlash
- ✅ Reyting va baholash tizimi
- ✅ Kategoriyalar bo'yicha filtrlash
- ✅ Responsive dizayn

## 🛠️ Texnologiyalar

- **Backend**: Django 5.2.4 (Python)
- **Frontend**: HTML, CSS, JavaScript, Bootstrap 5
- **Ma'lumotlar bazasi**: SQLite (rivojlanishda), PostgreSQL (production)
- **Xavfsizlik**: Django Authentication, CSRF himoyasi

## 📦 O'rnatish

### Talablar
- Python 3.8+
- pip
- virtualenv (tavsiya etiladi)

### 1. Loyihani klonlash
```bash
git clone <repository-url>
cd Agro_Savdo
```

### 2. Virtual environment yaratish
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Kerakli paketlarni o'rnatish
```bash
pip install -r requirements.txt
```

### 4. Ma'lumotlar bazasini sozlash
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Test ma'lumotlarini yaratish
```bash
python create_data.py
```

### 6. Serverni ishga tushirish
```bash
python manage.py runserver
```

Brauzerda `http://127.0.0.1:8000` manzilini oching.

## 👤 Admin panel

Admin panelga kirish uchun:
- URL: `http://127.0.0.1:8000/admin`
- Login: `+998901234567`
- Parol: `admin123456`

## 📁 Loyiha tuzilishi

```
Agro_Savdo/
├── config/                 # Django loyiha sozlamalari
│   ├── settings.py        # Asosiy sozlamalar
│   ├── urls.py           # Asosiy URL konfiguratsiyasi
│   └── wsgi.py           # WSGI sozlamalari
├── agroapp/              # Asosiy ilova
│   ├── models.py         # Ma'lumotlar bazasi modellari
│   ├── views.py          # View funksiyalari
│   ├── forms.py          # Formalar
│   ├── admin.py          # Admin panel sozlamalari
│   └── urls.py           # URL marshrutlari
├── templates/            # HTML shablonlar
│   ├── base.html         # Asosiy shablon
│   └── agroapp/          # Ilova shablonlari
├── static/               # Statik fayllar
│   ├── css/             # CSS stillar
│   └── js/              # JavaScript fayllar
├── media/               # Yuklangan fayllar
├── boshqa/              # Mavjud shablon fayllari
├── manage.py            # Django boshqaruv fayli
└── README.md            # Bu fayl
```

## 🗄️ Ma'lumotlar bazasi modellari

### User (Foydalanuvchi)
- `phone_number` - Telefon raqami (unique)
- `first_name`, `last_name` - Ism va familiya
- `email` - Email (ixtiyoriy)
- `user_type` - Foydalanuvchi turi (dehqon/sotib oluvchi)
- `rating` - O'rtacha reyting
- `profile_image` - Profil rasmi

### Category (Kategoriya)
- `name` - Kategoriya nomi
- `description` - Tavsif
- `image` - Kategoriya rasmi

### Announcement (E'lon)
- `title` - Sarlavha
- `description` - Tavsif
- `price` - Narxi
- `quantity` - Miqdori
- `unit` - Birlik
- `category` - Kategoriya
- `user` - Foydalanuvchi
- `status` - Holat (active/draft/inactive)
- `location` - Manzil
- `contact_phone` - Aloqa telefon raqami

### Rating (Reyting)
- `user` - Baholangan foydalanuvchi
- `rater` - Baholovchi
- `announcement` - E'lon
- `rating` - Baho (1-5)
- `comment` - Izoh

### Image (Rasm)
- `announcement` - E'lon
- `image` - Rasm fayli
- `caption` - Sarlavha
- `is_primary` - Asosiy rasm

## 🎨 Frontend xususiyatlari

### Dizayn
- Bootstrap 5 framework
- Responsive dizayn
- Zamonaviy va chiroyli interfeys
- "boshqa" shabloniga asoslangan

### JavaScript funksiyalari
- Telefon raqami formatlash
- Rasm oldindan ko'rish
- Drag & drop rasm yuklash
- Reyting yulduzlari
- Qidirish va filtrlash
- Smooth scrolling
- Alert avtomatik yashirish

## 🔧 Sozlash

### Environment variables
`.env` fayl yarating va quyidagilarni qo'shing:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### Production sozlamalari
Production uchun quyidagilarni o'zgartiring:

1. `settings.py` da `DEBUG = False`
2. `ALLOWED_HOSTS` ni sozlang
3. `SECRET_KEY` ni o'zgartiring
4. PostgreSQL ma'lumotlar bazasini ishlatish
5. Static fayllarni to'plash: `python manage.py collectstatic`

## 🚀 Deployment

### Heroku uchun
```bash
# requirements.txt yarating
pip freeze > requirements.txt

# Procfile yarating
echo "web: gunicorn config.wsgi" > Procfile

# runtime.txt yarating
echo "python-3.12.5" > runtime.txt
```

### Docker uchun
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 🧪 Testlash

```bash
# Barcha testlarni ishga tushirish
python manage.py test

# Ma'lum bir testni ishga tushirish
python manage.py test agroapp.tests
```


## 🤝 Hissa qo'shish

1. Repositoryni fork qiling
2. Feature branch yarating (`git checkout -b feature/amazing-feature`)
3. O'zgarishlarni commit qiling (`git commit -m 'Add amazing feature'`)
4. Branchga push qiling (`git push origin feature/amazing-feature`)
5. Pull Request yarating


## 📞 Aloqa

Savollar va takliflar uchun:
- Email: atojiyev2197@gmail.com

## 🙏 Minnatdorchilik

- Django jamoasiga
- Bootstrap jamoasiga
- Font Awesome jamoasiga
- Barcha open source loyihalar jamoasiga

---

**AgroSavdo** - Dehqonlar va sotib oluvchilar uchun zamonaviy platforma! 🌱 