# Pemodelan Harga Saham dengan Random Walk dan Monte Carlo

Proyek ini memodelkan harga tiga saham Indonesia dari sektor berbeda, lalu menguji seberapa baik tiap model menggambarkan ketidakpastian harga. Dibuat untuk tugas besar mata kuliah CDK2DAB3 Pemodelan, Simulasi, dan Optimasi, Program Studi Data Sains, Universitas Telkom.


## Saham dan model

| Saham | Sektor | Model | Penanggung jawab |
|---|---|---|---|
| ANTM | Basic Materials | Random walk normal, sigma 120 hari terakhir | Fahmi |
| TLKM | Infrastruktur | EWMA (lambda 0,98) dengan inovasi Student-t | Seno |
| BBRI | Keuangan | EWMA (lambda 0,94) dengan inovasi normal | Hafizh |

Pembandingnya adalah random walk normal dengan sigma tetap.

## Metode

- **Data:** harga penutupan harian dari Yahoo Finance, 2 Januari sampai 15 Desember 2026 (230 hari per saham).
- **Pembagian data:** 184 hari pertama untuk data latih dan 46 hari terakhir untuk data uji. Parameter model hanya dihitung dari data latih.
- **Simulasi:** 1.000 jalur harga selama 46 hari, dengan seed 42.
- **Skenario:** `mu` dari data (tren 2026 berlanjut) dan `mu = 0` (harga bergerak tanpa arah).

## Hasil uji

Setiap sel berisi nilai untuk `mu` dari data / `mu = 0`.

| Saham | Model | Cakupan (%) | Lebar rentang (%) | MAE (%) |
|---|---|---|---|---|
| ANTM | Random walk dasar | 95,7 / 95,7 | 55,1 / 55,5 | 11,9 / 12,6 |
| ANTM | Sigma 120 hari | 93,5 / 93,5 | 49,8 / 50,2 | 11,9 / 12,6 |
| TLKM | Random walk dasar | 95,7 / 91,3 | 40,1 / 42,7 | 5,2 / 10,0 |
| TLKM | EWMA, Student-t | 95,7 / 87,0 | 32,5 / 34,6 | 5,0 / 9,4 |
| BBRI | Random walk dasar | 89,1 / 87,0 | 30,0 / 30,8 | 5,0 / 5,9 |
| BBRI | EWMA, normal | 84,8 / 82,6 | 24,4 / 25,0 | 5,1 / 5,9 |

- **Cakupan:** persen hari uji ketika harga asli berada di dalam rentang prediksi 5% sampai 95%. Idealnya sekitar 90%.
- **Lebar rentang:** rata-rata lebar rentang prediksi terhadap harga awal simulasi.
- **MAE:** rata-rata selisih mutlak antara median prediksi dan harga asli.

Model pilihan memberi rentang yang lebih sempit daripada random walk dasar, tetapi cakupannya umumnya sedikit turun. Uji ini hanya memakai satu periode, jadi belum membuktikan model mana yang lebih baik secara umum.

## Struktur repo

```
├─ data/                           harga harian ANTM, TLKM, dan BBRI (CSV)
├─ notebooks/
│  ├─ 01_random_walk_dasar.ipynb   random walk sederhana untuk tiga saham
│  ├─ 02_model_ANTM.ipynb          model ANTM
│  ├─ 02_model_TLKM.ipynb          model TLKM
│  ├─ 02_model_BBRI.ipynb          model BBRI
│  └─ final_notebook.ipynb         gabungan dan perbandingan tiga saham
├─ src/alat_uji.py                 aturan uji dan fungsi bersama
├─ rencana.md                      rencana kerja kelompok
└─ requirements.txt
```

Mulai dari [final_notebook.ipynb](notebooks/final_notebook.ipynb) untuk melihat hasil lengkap, termasuk penjelasan skenario dan faktor eksternal.

## Cara menjalankan

### Google Colab

1. Buka `notebooks/final_notebook.ipynb` di Colab, lalu pilih **Runtime > Run all**.
2. Saat diminta, unggah `src/alat_uji.py` dan ketiga file CSV dari folder `data/` sekaligus.

### Komputer sendiri

```bash
git clone https://github.com/Archants/Monte-Carlo-Model-for-Prediction-Stocks-Price.git
cd Monte-Carlo-Model-for-Prediction-Stocks-Price
pip install -r requirements.txt
```

Buka notebook di folder `notebooks/` dengan Jupyter atau VS Code, lalu jalankan semua sel.
