# 🧠 Sistem Pakar Pola Asuh - Jaringan Saraf Tiruan

> Aplikasi web berbasis Machine Learning untuk memprediksi pola asuh anak menggunakan metode Jaringan Saraf Tiruan (Neural Network) dengan framework Flask dan Keras.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.x-black?style=flat-square&logo=flask)
![Keras](https://img.shields.io/badge/Keras-Deep%20Learning-red?style=flat-square&logo=keras)
![MySQL](https://img.shields.io/badge/MySQL-8.x-orange?style=flat-square&logo=mysql)
![Status](https://img.shields.io/badge/Status-Production-green?style=flat-square)

---

## 📸 Screenshot

### 🏠 Form Kuesioner
![Dashboard](screenshots/dashboard.png)

### 📊 Hasil Prediksi
![Result](screenshots/result.png)

### 🔐 Panel Admin
![Admin](screenshots/admin.png)

---

## ✨ Fitur Utama

### 🏠 Halaman Publik
- **Form Kuesioner** — Input penilaian perilaku anak (skala 1-6) per variabel
- **Hasil Prediksi** — Menampilkan prediksi pola asuh beserta tingkat kepercayaan dan keterangan lengkap
- **Probabilitas** — Menampilkan persentase probabilitas untuk setiap kategori pola asuh

### 🔐 Panel Admin
- **Manajemen Output** — CRUD kategori hasil prediksi beserta keterangannya
- **Manajemen Variabel** — CRUD pertanyaan/variabel kuesioner
- **Update Model** — Melatih ulang dan memperbarui model ML secara langsung dari web
- **Login Admin** — Autentikasi aman dengan enkripsi MD5

---

## 🛠️ Tech Stack

| Komponen | Teknologi |
|----------|-----------|
| Backend | Python + Flask |
| Machine Learning | Keras (TensorFlow) |
| Data Processing | Pandas, NumPy, Scikit-learn |
| Database | MySQL (via XAMPP) |
| Model Serialization | Joblib |
| Auth | Session + MD5 Hashing |

---

## ⚙️ Instalasi & Menjalankan Project

### Prasyarat
- Python 3.10+
- XAMPP (Apache + MySQL)
- pip

### 1. Clone Repository
```bash
git clone https://github.com/vikhatrivicika/jaringan-saraf-tiruan.git
cd jaringan-saraf-tiruan
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Environment
```bash
cp .env.example .env
```

Edit file `.env` sesuai konfigurasi lokal kamu:
```env
SECRET_KEY=your_secret_key
DB_HOST=127.0.0.1
DB_USER=root
DB_PASSWORD=
DB_NAME=jaringan_saraf_tiruan
```

### 4. Setup Database
- Jalankan XAMPP (Apache + MySQL)
- Buka phpMyAdmin: `http://localhost/phpmyadmin`
- Buat database baru bernama `jaringan_saraf_tiruan`
- Import file SQL yang tersedia

### 5. Jalankan Aplikasi
```bash
python3 app.py
```

Buka di browser: `http://127.0.0.1:5000`

---

## 📁 Struktur Folder

```
jaringan-saraf-tiruan/
├── app.py                  # Main Flask application
├── tambah_model.py         # Script training model ML
├── .env.example            # Contoh konfigurasi environment
├── .gitignore
├── requirements.txt
├── model/                  # File model ML (tidak diikutkan ke repo)
│   ├── *.h5                # Model Keras
│   └── *.joblib            # Scaler & Encoder
├── static/                 # CSS, JS, Images
├── templates/              # HTML templates
│   └── admin/              # Template halaman admin
└── screenshots/            # Screenshot aplikasi
```

---

## 🧬 Cara Kerja

1. **Input** — Pengguna mengisi kuesioner penilaian perilaku anak (skala 1-6)
2. **Preprocessing** — Data dinormalisasi menggunakan StandardScaler
3. **Prediksi** — Model Neural Network (Keras) memproses data
4. **Output** — Sistem menampilkan kategori pola asuh beserta tingkat kepercayaan dan keterangan

### Kategori Pola Asuh
- **Permisif** — Pola asuh dengan sedikit batasan dan aturan
- **Otoriter** — Pola asuh dengan aturan ketat dan disiplin tinggi
- **Demokratis** — Pola asuh seimbang antara kebebasan dan aturan

---

## 👨‍💻 Developer

Dikembangkan sebagai project akhir mata kuliah **Jaringan Saraf Tiruan**.

> Dibuat dengan ❤️ menggunakan Python, Flask & Keras

---

## 📄 License

Project ini bersifat open source untuk keperluan akademik.
