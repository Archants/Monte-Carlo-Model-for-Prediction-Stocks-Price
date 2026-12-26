from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

N_PATHS = 1000
SEED = 42
TRAIN_DAYS = 184
TEST_DAYS = 46
PITA = (5, 95)
HIST_DAYS = 60
Z_CI = 1.96


def cari_csv(ticker):
    sini = Path(__file__).resolve().parent
    for folder in [sini.parent / "data", Path("data"), Path("../data"), sini, Path(".")]:
        berkas = folder / f"{ticker}.csv"
        if berkas.exists():
            return berkas
    raise FileNotFoundError(f"{ticker}.csv tidak ditemukan. Cek ticker, lalu taruh file di folder data/ atau unggah di Colab")


def muat_data(ticker):
    df = pd.read_csv(cari_csv(ticker), parse_dates=["Date"]).set_index("Date")
    close = df["Close"]
    if len(close) != TRAIN_DAYS + TEST_DAYS:
        raise ValueError(f"Data {ticker} berisi {len(close)} baris, seharusnya {TRAIN_DAYS + TEST_DAYS}")
    return close.iloc[:TRAIN_DAYS], close.iloc[TRAIN_DAYS:]


def return_log(latih):
    return np.log(latih).diff().dropna()


def ci_mu(latih):
    ret_latih = return_log(latih)
    mu = ret_latih.mean()
    galat = Z_CI * ret_latih.std() / np.sqrt(len(ret_latih))
    return pd.DataFrame([{
        "Jumlah return": len(ret_latih),
        "mu harian (%)": mu * 100,
        "Batas bawah (%)": (mu - galat) * 100,
        "Batas atas (%)": (mu + galat) * 100,
        "Memuat nol": bool(mu - galat <= 0 <= mu + galat),
    }], index=["CI 95% mu"]).round(3)


def random_walk_dasar(S0, ret_latih, mu, horizon, n_paths, rng):
    r = rng.normal(mu, ret_latih.std(), size=(horizon, n_paths))
    jalur = S0 * np.exp(np.cumsum(r, axis=0))
    return np.vstack([np.full(n_paths, S0), jalur])


def jalankan(model, latih):
    ret_latih = return_log(latih)
    S0 = latih.iloc[-1]
    hasil = {}
    for nama_mu, mu in {"data": ret_latih.mean(), "nol": 0.0}.items():
        rng = np.random.default_rng(SEED)
        jalur = model(S0, ret_latih.copy(), mu, TEST_DAYS, N_PATHS, rng)
        if jalur.shape != (TEST_DAYS + 1, N_PATHS):
            raise ValueError(f"Bentuk hasil model {jalur.shape}, seharusnya {(TEST_DAYS + 1, N_PATHS)}")
        hasil[nama_mu] = jalur
    return hasil


def evaluasi(jalur, uji):
    aktual = uji.values
    bawah, atas = np.percentile(jalur[1:], PITA, axis=1)
    tengah = np.median(jalur[1:], axis=1)
    selisih = np.abs(tengah - aktual)
    return {
        "Cakupan (%)": np.mean((aktual >= bawah) & (aktual <= atas)) * 100,
        "Lebar rentang (%)": np.mean(atas - bawah) / jalur[0, 0] * 100,
        "MAE (Rp)": np.mean(selisih),
        "MAE (%)": np.mean(selisih / aktual) * 100,
    }


def tabel_hasil(model_jalur, uji):
    baris = [
        {"Model": nama, "mu": nama_mu, **evaluasi(jalur, uji)}
        for nama, per_mu in model_jalur.items()
        for nama_mu, jalur in per_mu.items()
    ]
    return pd.DataFrame(baris).set_index(["Model", "mu"]).round(1)


def gambar_jalur(jalur, latih, uji, judul, dengan_aktual):
    tanggal = latih.index[-1:].append(uji.index)
    bawah, atas = np.percentile(jalur, PITA, axis=1)
    hist = latih.iloc[-HIST_DAYS:]

    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(hist.index, hist.values, color="black", linewidth=1.8, label="Harga latih")
    if not dengan_aktual:
        ax.plot(tanggal, jalur[:, :100], linewidth=0.8, alpha=0.4)
    ax.fill_between(tanggal, bawah, atas, color="tab:blue", alpha=0.15, label=f"Rentang {PITA[0]}-{PITA[1]}%")
    ax.plot(tanggal, np.median(jalur, axis=1), color="tab:red", linewidth=2, label="Median prediksi")
    if dengan_aktual:
        ax.plot(uji.index, uji.values, color="tab:orange", linewidth=2, label="Harga asli (uji)")
    ax.set_title(judul)
    ax.set_ylabel("Harga (Rp)")
    ax.legend(loc="best")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def gambar(per_mu, latih, uji, judul):
    for nama_mu, jalur in per_mu.items():
        gambar_jalur(jalur, latih, uji, f"{judul}, mu {nama_mu}, simulasi {N_PATHS} jalur", False)
        gambar_jalur(jalur, latih, uji, f"{judul}, mu {nama_mu}, uji dengan harga asli", True)
