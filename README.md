# 🚲 Bike Sharing Dashboard

Dashboard interaktif untuk menganalisis pola peminjaman sepeda berdasarkan musim, jam, cuaca, dan tipe hari menggunakan dataset Bike Sharing (2011–2012).

## 📁 Struktur Direktori

```
submission
├── dashboard
│   ├── main_data.csv
│   └── dashboard.py
├── data
│   ├── day.csv
│   └── hour.csv
├── notebook.ipynb
├── README.md
├── requirements.txt
└── url.txt
```

## 🔍 Pertanyaan Bisnis

1. Bagaimana pengaruh musim terhadap total jumlah peminjaman sepeda? Musim mana yang memiliki rata-rata peminjaman tertinggi dan terendah?
2. Pada jam berapa saja puncak peminjaman sepeda terjadi dalam sehari, dan apakah pola tersebut berbeda antara hari kerja dan hari libur/akhir pekan?

## ⚙️ Setup Environment

### 1. Clone atau Download Proyek

Download dan ekstrak folder `submission`, lalu buka di terminal.

### 2. Buat Virtual Environment (Opsional tapi Direkomendasikan)

```bash
python -m venv venv
```

Aktifkan virtual environment:

```bash
# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install Semua Library

```bash
pip install -r requirements.txt
```

## 🚀 Menjalankan Dashboard

Pastikan Anda berada di dalam folder `submission/`, lalu jalankan:

```bash
streamlit run dashboard/dashboard.py
```

Dashboard akan otomatis terbuka di browser pada alamat:

```
http://localhost:8501
```

## 📊 Fitur Dashboard

- **Filter Interaktif** — Filter berdasarkan tahun, musim, dan rentang tanggal
- **Metrik Utama** — Total peminjaman, rata-rata harian, casual, dan registered
- **Tren Harian** — Grafik tren peminjaman harian
- **Analisis Musim** — Bar chart dan box plot per musim
- **Pola Per Jam** — Line chart dan heatmap jam × hari dalam seminggu
- **Clustering** — Analisis cluster tingkat permintaan (Rendah/Sedang/Tinggi)
- **Statistik Tambahan** — Tabel cuaca dan proporsi tipe pengguna
