# Rencana Tugas Besar: Pemodelan Harga Saham dengan Monte Carlo

Mata kuliah CDK2DAB3 Pemodelan, Simulasi, dan Optimasi. Dokumen ini adalah rencana kerja bersama kelompok. Boleh diubah lewat diskusi.

## 1. Tujuan
Memodelkan harga 3 saham dari sektor berbeda dengan random walk dan simulasi Monte Carlo, lalu menilai seberapa baik tiap model menggambarkan ketidakpastian harga ke depan.

| Sektor | Saham | Ticker Yahoo Finance |
|---|---|---|
| Keuangan | BBRI | `BBRI.JK` |
| Infrastruktur | Telkom | `TLKM.JK` |
| Pertambangan | ANTM | `ANTM.JK` |

## 2. Data
- Sumber: Yahoo Finance, hanya baris tahun 2026.
- File bersih ada di `data/BBRI.csv`, `data/TLKM.csv`, `data/ANTM.csv`.
- Isi: 230 baris per saham (2 Jan sampai 15 Des 2026), kolom `Date, Open, High, Low, Close, Adj Close, Volume`, urut dari tanggal lama ke baru.
- Baris dividen dari Yahoo tidak dimasukkan ke CSV.
- Yang dipakai untuk pemodelan: kolom `Close`.

## 3. Status saat ini
- [x] Tiga saham dipilih
- [x] Data 2026 diunduh dan dibersihkan (CSV)
- [x] Notebook random walk sederhana untuk 3 saham: `notebooks/01_random_walk_dasar.ipynb`
- [x] Progress pekan 14 dikumpulkan
- [ ] Model per saham (tahap 3)
- [ ] Evaluasi dan perbandingan model (tahap 4)
- [ ] Notebook Colab akhir dan laporan (tahap 5)

## 4. Model dasar (sudah ada, acuan untuk semua)
Random walk normal pada return log harian:

`S(t+1) = S(t) * exp(r)`, dengan `r ~ N(mu, sigma)`

`mu` dan `sigma` dihitung dari return log harian masing-masing saham. Simulasi diulang `N_PATHS` kali untuk mendapat banyak kemungkinan jalur harga.

## 5. Sifat data dan model yang diusulkan per saham
Hasil pengecekan return log harian 2026:

| | BBRI | TLKM | ANTM |
|---|---|---|---|
| Harga awal ke akhir | 3.640 ke 2.900 | 3.470 ke 2.180 | 3.210 ke 2.600 |
| Volatilitas tahunan | 38% | 50% | 59% |
| Skewness | -0,98 | -0,67 | -0,18 |
| Excess kurtosis (ekor tebal) | 9,5 | 8,2 | 2,6 |
| Volatility clustering (korelasi r^2, lag 2) | 0,25 | 0,29 | 0,08 |

Catatan penting dari data:
- Pada 16 sampai 20 Okt 2026 ketiga saham jatuh tajam lalu memantul bersamaan. Ini kejadian pasar, bukan salah data.
- Ketiga saham turun sepanjang 2026, jadi rata-rata return negatif. Jangan diekstrapolasi mentah-mentah. Setiap model dijalankan dua skenario: `mu` dari data dan `mu = 0`.

Usulan model (tiap model dibandingkan dengan model dasar):

| Saham | Model usulan | Alasan |
|---|---|---|
| BBRI | Bootstrap return historis, atau Student-t | Skew negatif dan ekor tebal. Distribusi normal meremehkan risiko turun tajam. |
| TLKM | Volatilitas berubah-ubah (EWMA, lanjut GARCH(1,1) jika sempat) dengan inovasi Student-t | Volatility clustering paling kuat dan ekor tebal. |
| ANTM | Random walk normal dengan `sigma` dari jendela terbaru (mis. 60 sampai 120 hari terakhir) | Ekor paling mendekati normal, tetapi volatilitas menurun di paruh kedua tahun. |

Pembanding opsional dari materi Week 14: model binomial `u`, `d`, `p` yang dikalibrasi dari data.

## 6. Pembagian tugas
Isi dengan nama masing-masing setelah disepakati.

| Saham | Penanggung jawab | Notebook |
|---|---|---|
| BBRI | (isi) | `notebooks/model_BBRI.ipynb` |
| TLKM | (isi) | `notebooks/model_TLKM.ipynb` |
| ANTM | (isi) | `notebooks/model_ANTM.ipynb` |
| Notebook gabungan dan laporan | (isi) | `notebooks/final_colab.ipynb` |

## 7. Parameter simulasi
- Horizon prediksi: 30 hari bursa ke depan (bisa diubah).
- Jumlah jalur: 1.000 untuk eksplorasi, 10.000 untuk hasil akhir.
- `SEED` dibuat tetap agar hasil bisa diulang.
- Keluaran: jalur contoh, rata-rata, median, pita 5% sampai 95%, histogram harga akhir.

## 8. Evaluasi (backtest dalam data 2026)
- Latih pada sekitar 80% pertama data (Jan sampai sekitar Sep), uji pada sekitar 20% terakhir.
- Ukuran:
  1. Coverage: persen harga aktual yang jatuh di dalam pita 5%-95% (target mendekati 90%).
  2. RMSE dan MAPE dari jalur rata-rata terhadap harga aktual.
  3. Lebar pita (lebih sempit lebih baik asal coverage tetap terjaga).
- Random walk tidak menebak arah. Nilainya ada pada sebaran ketidakpastian, jadi coverage lebih penting daripada error titik.

## 9. Tahapan dan urutan kerja
1. Persiapan: saham, data, struktur folder (selesai)
2. Progress pekan 14: random walk sederhana, 3 saham (selesai)
3. Model per saham, satu orang satu saham
4. Evaluasi dan perbandingan model
5. Notebook Colab akhir, kesimpulan lintas saham, laporan kelompok

## 10. Struktur repo
```
data/          CSV tiga saham
notebooks/     notebook (dasar, per saham, gabungan)
src/           fungsi bersama (baca data, simulasi, evaluasi)
requirements.txt
rencana.md     (file ini)
README.md
```
Rencana struktur kode di `src/`: `data.py` (baca CSV dan hitung return), `models.py` (tiap model simulasi), `evaluate.py` (backtest dan metrik). Semua fungsi menerima `ticker` supaya bisa dipakai ulang untuk saham mana pun.

## 11. Cara menjalankan
1. Pasang kebutuhan: `pip install -r requirements.txt`
2. Buka `notebooks/01_random_walk_dasar.ipynb`. Atur `N_PATHS`, `HORIZON`, `MU_MODE`, `SEED` di sel pertama, lalu Run all.
3. Di Google Colab, unggah notebook dan tiga file CSV saat tombol unggah muncul.

## 12. Kesepakatan kerja
- Tiap anggota bekerja di notebook sendiri agar tidak bentrok.
- Gunakan path relatif (`data/BBRI.csv`) supaya kode jalan di komputer siapa pun dan di Colab.
- Tulis pengaturan percobaan di sel paling atas notebook.
- Hasil simulasi adalah latihan kuliah, bukan saran investasi.

## 13. Pertanyaan yang belum terjawab (tanyakan ke dosen)
- Tanggal deadline dan format laporan tugas besar akhir (apakah ada tabel kontribusi).
- Apakah ada model wajib atau jumlah minimal model.
- Apakah data boleh melebihi tahun 2026.
