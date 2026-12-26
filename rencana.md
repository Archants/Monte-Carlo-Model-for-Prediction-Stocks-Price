# Rencana Tugas Besar: Pemodelan Harga Saham dengan Monte Carlo

Mata kuliah CDK2DAB3 Pemodelan, Simulasi, dan Optimasi. Dokumen ini adalah rencana kerja bersama kelompok. Boleh diubah lewat diskusi.

## 1. Tujuan
Memodelkan harga 3 saham dari sektor berbeda dengan random walk dan simulasi Monte Carlo, lalu menilai seberapa baik tiap model menggambarkan ketidakpastian harga ke depan.

| Sektor | Saham | Ticker Yahoo Finance |
|---|---|---|
| Keuangan | BBRI | `BBRI.JK` |
| Infrastruktur | Telkom | `TLKM.JK` |
| Basic Materials | ANTM | `ANTM.JK` |

## 2. Data
- Sumber: Yahoo Finance, hanya baris tahun 2026.
- File bersih ada di `data/BBRI.csv`, `data/TLKM.csv`, `data/ANTM.csv`.
- Isi: 230 baris per saham (2 Jan sampai 15 Des 2026), kolom `Date, Open, High, Low, Close, Adj Close, Volume`, urut dari tanggal lama ke baru.
- Data tidak diunduh ulang. Semua anggota memakai CSV yang sama di folder `data/`.
- Yang dipakai untuk pemodelan: kolom `Close`.

## 3. Status saat ini
- [x] Tiga saham dipilih
- [x] Data 2026 diunduh dan dibersihkan (CSV)
- [x] Notebook random walk sederhana untuk 3 saham: `notebooks/01_random_walk_dasar.ipynb`
- [x] Progress pekan 14 dikumpulkan
- [x] Pembagian saham, aturan uji, dan jadwal disepakati (26 Des 2026)
- [ ] Model per saham, satu orang satu saham (tahap 3)
- [ ] Gabungan, perbandingan, dan laporan (tahap 4 dan 5)

## 4. Model dasar (sudah ada, acuan untuk semua)
Random walk normal pada return log harian:

`S(t+1) = S(t) * exp(r)`, dengan `r ~ N(mu, sigma)`

`mu` dan `sigma` dihitung dari return log harian data latih. Simulasi diulang `N_PATHS` kali untuk mendapat banyak kemungkinan jalur harga. Model ini tersedia di `src/alat_uji.py` sebagai pembanding.

## 5. Sifat data dan usulan model per saham
Dihitung dari return log harian **data latih saja** (183 return, sampai 12 Okt 2026), supaya alasan memilih model tidak memakai informasi dari data uji.

| | BBRI | TLKM | ANTM |
|---|---|---|---|
| Harga awal ke akhir data latih | 3.640 ke 3.110 | 3.470 ke 2.280 | 3.210 ke 3.050 |
| Volatilitas tahunan | 33% | 45% | 59% |
| Skewness | 0,16 | -0,98 | 0,03 |
| Excess kurtosis (ekor tebal) | 0,9 | 7,5 | 1,7 |
| Korelasi r^2 lag 1 (volatility clustering) | 0,30 | 0,33 | 0,15 |
| Korelasi r^2 lag 2 | 0,08 | 0,12 | -0,03 |
| Penurunan harian terbesar | -6,0% (28 Jan) | -14,9% (8 Jun) | -11,8% (3 Jun) |
| `sigma` harian: 60 hari / 120 hari / semua | 1,67% / 2,23% / 2,07% | 1,81% / 2,82% / 2,86% | 2,14% / 3,35% / 3,70% |

Catatan penting dari data:
- Ketiga saham turun selama masa latih, jadi rata-rata return negatif. Jangan diekstrapolasi mentah-mentah. Setiap model dijalankan dua skenario: `mu` dari data dan `mu = 0`.
- Dividen ikut terbaca sebagai penurunan. Pada tanggal dividen, harga `Close` turun 4,9% (BBRI), 6,1% (TLKM), dan 3,9% (ANTM). Dengan `Adj Close`, `mu` harian BBRI berubah dari -0,09% menjadi -0,05%, TLKM dari -0,23% menjadi -0,19%, dan ANTM dari -0,03% menjadi 0,01%. Kolom `Close` tetap dipakai, tetapi hal ini perlu dijelaskan di analisis.
- Pada 16 sampai 20 Okt 2026 ketiga saham jatuh tajam lalu memantul. Kejadian ini ada di data uji, jadi hanya boleh dipakai untuk membahas hasil uji, bukan sebagai alasan memilih model.

Usulan model. Ini hanya usulan, keputusan model ada di tiap anggota.

| Saham | Usulan | Alasan dari data latih |
|---|---|---|
| BBRI | Bootstrap return historis, atau volatilitas berubah-ubah (EWMA) | Bootstrap tidak perlu menganggap return berdistribusi normal. EWMA beralasan karena korelasi r^2 lag 1 cukup kuat (0,30). |
| TLKM | EWMA, dengan inovasi Student-t jika perlu | Ekor paling tebal (7,5) dan korelasi r^2 lag 1 paling kuat (0,33). |
| ANTM | Random walk normal dengan `sigma` dari jendela terbaru data latih | Volatilitas menurun: 3,70% di seluruh data latih, 2,14% di 60 hari terakhir. Ekornya tidak terlalu tebal (1,7). |

Catatan per usulan:
- BBRI: ekor data latih tipis (0,9), jadi hasil bootstrap bisa mirip model dasar. Bootstrap juga tidak bisa menghasilkan penurunan harian yang lebih besar dari yang ada di data latih (sekitar 6%). Keduanya bahan analisis, bukan kesalahan.
- Student-t: skalakan supaya simpangan bakunya sama dengan data, yaitu kalikan dengan `sigma * sqrt((df - 2) / df)`, dengan `df > 2`. Jika memakai `scipy` untuk mencari `df`, tambahkan ke `requirements.txt`.
- ANTM: tulis pilihan jendela dan cara memilihnya sebelum melihat hasil uji. Usulan: bandingkan 60 hari, 120 hari, dan semua hari dengan memakai 46 hari terakhir data latih sebagai validasi. `sigma` dihitung dari 138 hari sebelumnya. Pilih cakupan yang paling dekat dengan 90%, dan jika sama pilih rentang tersempit.

Pembanding opsional dari materi Week 14: model binomial `u`, `d`, `p` yang dikalibrasi dari data latih.

Semua usulan di atas tetap random walk. Yang berbeda hanya cara mengambil langkah acaknya.

### Arti skenario
Tugas meminta setiap skenario dijelaskan dengan data historis dan faktor eksternal.

| Skenario | Arti |
|---|---|
| `mu` dari data | Tren turun 2026 berlanjut |
| `mu = 0` | Tren turun berhenti, harga bergerak tanpa arah |

Untuk tiap skenario, tiap anggota menjawab tiga hal tentang sahamnya:
1. Apa arti skenario itu untuk saham ini?
2. Apa buktinya di data historis? Misalnya rata-rata return atau perubahan volatilitas.
3. Faktor eksternal apa yang mendukungnya? Sertakan sumber berita atau data.

Untuk ANTM, kedua skenario hampir sama karena `mu` data latihnya dekat nol (-0,03%). Pada model dasar, median harga hari ke-46 adalah Rp3.046 dan Rp3.085. Jelaskan apa adanya, tidak perlu menambah skenario.

### Confidence interval (CI) 95% untuk `mu`
Dipakai sebagai bukti dari data historis saat menjelaskan skenario. Rumusnya `rata-rata return ± 1,96 * s / akar(n)`, dihitung dari 183 return data latih dengan `au.ci_mu(latih)`.

| Saham | `mu` harian | CI 95% |
|---|---|---|
| BBRI | -0,09% | -0,39% sampai 0,21% |
| TLKM | -0,23% | -0,64% sampai 0,19% |
| ANTM | -0,03% | -0,56% sampai 0,51% |

- Ketiga CI memuat nol. Data belum cukup kuat untuk menyatakan tren harian berbeda dari nol, jadi skenario `mu = 0` masuk akal. Ini bukan bukti bahwa trennya memang nol.
- CI berbeda dari rentang 5% sampai 95%. CI menunjukkan ketelitian perkiraan `mu`, sedangkan rentang menunjukkan sebaran harga. Harga asli dibandingkan dengan rentang, bukan dengan CI.

### Faktor eksternal
Contoh faktor eksternal yang bisa dicari (belum dicek, perlu sumber):
- BBRI: suku bunga BI, kualitas kredit
- TLKM: persaingan dan kebijakan telekomunikasi
- ANTM: harga nikel dan emas, kebijakan mineral

Yang sudah ditemukan, baru dari ringkasan pencarian. Baca artikelnya sebelum dikutip:
- 16 Okt 2026 (masa uji): [IHSG turun 11,57%](https://market.bisnis.com/read/20261016/7/2013245/ihsg-ditutup-ambles-1157-ke-5185-usai-peringatan-msci) setelah [MSCI mewacanakan status Standalone Market untuk Indonesia](https://market.bisnis.com/read/20261016/7/2013262/msci-wacanakan-standalone-market-ihsg-anjlok-terdalam-sejak-1998).
- 19 Okt 2026 (masa uji): [batas turun harian saham menjadi 7%](https://market.bisnis.com/read/20261019/7/2013651/bei-pangkas-batas-auto-rejection-bawah-arb-jadi-asimetris-7), sebelumnya 15%. Model tidak mengenal batas ini, jadi sebutkan sebagai keterbatasan.
- 8 Jun 2026 (masa latih): [TLKM turun 14,86%](https://katadata.co.id/finansial/bursa/6a2698ca61c05/ihsg-makin-merana-turun-ke-5342-saham-telkom-tlkm-arb-14-86) saat [IHSG turun 4,52%](https://market.bisnis.com/read/20260608/7/1979310/ihsg-ditutup-anjlok-452-ke-5342-saham-bbca-bbri-hingga-tlkm-kompak-ambrol). Penyebab khusus TLKM belum ditemukan.

## 6. Pembagian tugas
| Saham | Penanggung jawab | Notebook |
|---|---|---|
| ANTM | Fahmi | `notebooks/02_model_ANTM.ipynb` |
| TLKM | Seno | `notebooks/02_model_TLKM.ipynb` |
| BBRI | Hafizh | `notebooks/02_model_BBRI.ipynb` |
| Notebook gabungan dan laporan | Fahmi (koordinator) | `notebooks/final_colab.ipynb` |

Tiap penanggung jawab juga mencari faktor eksternal sahamnya dan menulis penjelasan skenarionya.

## 7. Aturan uji (sama untuk semua)
Nilai-nilai ini sudah diatur di `src/alat_uji.py`. Jangan diubah supaya hasil antar saham bisa dibandingkan.

| Aturan | Nilai |
|---|---|
| Data latih | 184 hari pertama (2 Jan sampai 12 Okt 2026) |
| Data uji | 46 hari terakhir (13 Okt sampai 15 Des 2026) |
| Parameter model | Hanya dihitung dari data latih |
| Harga awal simulasi | Harga penutupan hari terakhir data latih |
| Panjang prediksi | 46 hari, sama dengan data uji |
| Jumlah jalur | 1.000 (`N_PATHS`) |
| Seed | 42 (`SEED`), dibuat ulang sebelum tiap simulasi |
| Rentang prediksi | 5% sampai 95% |
| Garis tengah prediksi | Median jalur |
| Skenario `mu` | Dua: dari data latih, dan nol |
| Pembanding | Random walk normal dasar (`random_walk_dasar` di `src/alat_uji.py`) |

Yang bebas per anggota: jenis model, parameter model (mis. panjang jendela `sigma`), percobaan tambahan, serta penjelasan dan analisis.

## 8. Penilaian di tabel hasil
Tiga ukuran, dihitung untuk tiap model dan tiap skenario `mu`:
1. Cakupan: persen hari uji ketika harga asli berada di dalam rentang 5% sampai 95%. Idealnya sekitar 90%.
2. Lebar rentang: rata-rata lebar rentang 5% sampai 95% selama 46 hari, dalam persen dari harga awal simulasi. Jika cakupannya mirip, rentang yang lebih sempit lebih baik.
3. MAE: rata-rata selisih mutlak antara median jalur prediksi dan harga asli, dalam rupiah dan persen. Makin kecil makin baik. Pakai versi persen untuk membandingkan antarsaham.

Cakupan tidak boleh dibaca sendirian, karena rentang yang sangat lebar selalu memberi cakupan tinggi. Median dipakai karena rata-rata jalur terdorong naik oleh sifat eksponensial, bahkan saat `mu = 0`.

Random walk tidak menebak arah. Nilainya ada pada sebaran ketidakpastian, jadi cakupan dan lebar rentang lebih penting daripada MAE. Cakupan dihitung dari 46 hari yang saling berkaitan, jadi anggap angkanya gambaran kasar, bukan ukuran yang presisi.

## 9. Setoran per orang
Satu notebook `02_model_<TICKER>.ipynb`, dibuat sendiri oleh tiap anggota, yang berisi:
- grafik simulasi (jalur dan rentang 5% sampai 95%)
- grafik uji (prediksi dan harga asli)
- tabel hasil (cakupan, lebar rentang, dan MAE, random walk dasar dan model pilihan, dua skenario `mu`)
- CI 95% untuk `mu` (lihat bagian 5)
- alasan memilih model
- penjelasan dua skenario `mu`: arti, bukti dari data historis, dan faktor eksternal beserta sumbernya (lihat bagian 5)
- kesimpulan dari hasil uji

## 10. Jadwal
| Tanggal | Kegiatan |
|---|---|
| 26 Des | Pembagian tugas, aturan uji, dan kode bersama siap |
| 27 sampai 29 Des | Tiap anggota mengerjakan notebook sahamnya |
| 29 Des malam | Semua notebook selesai dan di-push |
| 30 Des | Fahmi menggabungkan dan mengecek hasil. Tenggat akhir |

## 11. Struktur repo
```
data/          CSV tiga saham
notebooks/     01_random_walk_dasar.ipynb (progress pekan 14)
               02_model_<TICKER>.ipynb (dibuat tiap anggota)
               final_colab.ipynb (nanti, gabungan)
src/           alat_uji.py (kode bersama)
requirements.txt
rencana.md     (file ini)
README.md
```

## 12. Kode bersama `src/alat_uji.py`
Berisi aturan uji dan fungsi yang dipakai semua anggota, supaya cara ujinya pasti sama.

| Fungsi | Kegunaan |
|---|---|
| `muat_data(ticker)` | Membaca CSV dan mengembalikan `latih`, `uji` |
| `return_log(latih)` | Return log harian data latih |
| `ci_mu(latih)` | CI 95% untuk `mu` harian data latih |
| `random_walk_dasar` | Model pembanding |
| `jalankan(model, latih)` | Menjalankan model untuk dua skenario `mu` |
| `tabel_hasil(model_jalur, uji)` | Tabel cakupan, lebar rentang, dan MAE |
| `gambar(per_mu, latih, uji, judul)` | Grafik simulasi dan grafik uji |

Cara memakai di notebook (contoh untuk ANTM):

```python
import sys
sys.path += ["../src", "src"]
import alat_uji as au

latih, uji = au.muat_data("ANTM")
display(au.ci_mu(latih))
dasar = au.jalankan(au.random_walk_dasar, latih)
au.gambar(dasar, latih, uji, "ANTM: random walk dasar")
au.tabel_hasil({"Random walk dasar": dasar}, uji)
```

Untuk model sendiri, buat fungsi dengan bentuk berikut, lalu jalankan dengan `au.jalankan`:

```python
def model_antm(S0, ret_latih, mu, horizon, n_paths, rng):
    ...

pilihan = au.jalankan(model_antm, latih)
au.gambar(pilihan, latih, uji, "ANTM: nama model")
au.tabel_hasil({"Random walk dasar": dasar, "Nama model": pilihan}, uji)
```

- Fungsi harus mengembalikan array berbentuk `(horizon + 1, n_paths)` dengan baris pertama berisi `S0`.
- Beri nama fungsi sesuai saham (`model_antm`, `model_tlkm`, `model_bbri`) supaya tidak saling menimpa di notebook gabungan.
- Pakai `rng` yang diberikan, jangan membuat generator acak sendiri.
- Nilai `mu` sudah ditentukan (dari data latih atau nol). Pakai nilai itu. Jika modelnya bootstrap, geser return historis supaya rata-ratanya sama dengan `mu`.

Menjalankan di komputer sendiri: `pip install -r requirements.txt`, lalu buka notebook dari folder `notebooks/`.

Menjalankan di Google Colab: unggah `alat_uji.py` dan CSV sahamnya lebih dulu, lalu jalankan notebook. Unggahan hilang saat sesi Colab berakhir, jadi perlu diunggah lagi di sesi baru. Sel unggahnya:

```python
from google.colab import files
files.upload()
```

## 13. Kesepakatan kerja
- Tiap anggota bekerja di notebook sendiri agar tidak bentrok saat di-push.
- Gunakan path relatif (`data/ANTM.csv`) supaya kode jalan di komputer siapa pun dan di Colab.
- Pengaturan percobaan ada di sel paling atas notebook.
- Hasil simulasi adalah latihan kuliah, bukan saran investasi.

## 14. Pertanyaan yang belum terjawab (tanyakan ke dosen)
- Tanggal pasti presentasi (perkiraan sekitar pekan 4 Januari 2027).
