# Monte-Carlo-Model-for-Prediction-Stocks-Price

Tugas besar CDK2DAB3 Pemodelan, Simulasi, dan Optimasi: memodelkan harga saham BBRI, TLKM, dan ANTM (data Yahoo Finance, 2026) dengan random walk dan simulasi Monte Carlo. Hasilnya latihan kuliah, bukan saran investasi.

Rencana lengkap, pembagian tugas, dan aturan uji ada di [rencana.md](rencana.md).

## Isi
- `data/`: CSV harga tiga saham
- `notebooks/01_random_walk_dasar.ipynb`: random walk sederhana, 3 saham
- `notebooks/02_model_<TICKER>.ipynb`: model per saham, dibuat tiap anggota
- `src/alat_uji.py`: aturan uji dan fungsi bersama untuk diimpor di notebook

## Menjalankan
```
pip install -r requirements.txt
```
Buka notebook di Jupyter atau VS Code, lalu Run all. Di Google Colab, unggah CSV sahamnya, dan untuk notebook model juga `alat_uji.py`. Contoh pemakaian ada di bagian 12 `rencana.md`.
