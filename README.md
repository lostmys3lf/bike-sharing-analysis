# Proyek Analisis Data: Bike Sharing Dataset

Proyek akhir Dicoding "Belajar Fundamental Analisis Data" menggunakan **Bike Sharing Dataset** (Capital Bikeshare, Washington D.C., periode 2011-2012). Proyek ini mencakup proses Data Wrangling, Exploratory Data Analysis (EDA), Visualization & Explanatory Analysis, Analisis Lanjutan (Clustering Manual Grouping dan Binning dengan `pd.cut()`), serta Dashboard Interaktif menggunakan Streamlit.

## Pertanyaan Bisnis

1. Bagaimana perbedaan pola jam puncak dan proporsi penyewaan antara pengguna `casual` dan `registered` pada hari kerja dibandingkan akhir pekan atau hari libur selama periode 2011 hingga 2012 untuk menentukan jadwal redistribusi armada sepeda?
2. Seberapa besar persentase penurunan rata-rata penyewaan per jam pada pengguna `casual` dibandingkan pengguna `registered` ketika kondisi cuaca memburuk dari cerah hingga hujan/salju ringan selama periode 2011 hingga 2012 untuk merancang strategi penyesuaian kapasitas armada dan promosi berbasis cuaca?

## Struktur Direktori

```text
.
├── dashboard/
│   ├── __init__.py
│   ├── dashboard.py
│   └── main_data.csv
├── data/
│   ├── day.csv
│   └── hour.csv
├── modules/
│   ├── __init__.py
│   ├── analysis.py
│   ├── cleaning.py
│   ├── config.py
│   ├── data_loader.py
│   └── visualization.py
├── .gitignore
├── notebook.ipynb
├── README.md
├── requirements.txt
└── url.txt
```

## Setup Environment

### Opsi 1: Menggunakan `uv` (Direkomendasikan di Windows CMD)

```cmd
uv venv --python 3.12
.venv\Scripts\activate
uv pip install -r requirements.txt
```

### Opsi 2: Menggunakan `venv` dan `pip` Standar

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

*(Untuk menjalankan ulang `notebook.ipynb` atau memeriksa kualitas kode di local, pasang juga `jupyter`, `nbconvert`, `ipykernel`, dan `pylint` ke dalam `.venv`.)*

## Menjalankan Dashboard Streamlit

Setelah environment aktif dan dependensi terpasang, jalankan perintah berikut dari root folder proyek:

```cmd
streamlit run dashboard\dashboard.py
```

## Menjalankan Notebook

Buka `notebook.ipynb` dengan memilih kernel `.venv`, atau jalankan seluruh sel secara non-interaktif melalui terminal:

```cmd
jupyter nbconvert --to notebook --execute --inplace notebook.ipynb
```
