"""Fungsi simulasi Monte Carlo (Beta-PERT & Triangular) untuk jadwal proyek."""

import numpy as np
import pandas as pd
from scipy import stats


def _hitung_durasi_jalur(sampel):
    """Menghitung durasi kedua jalur paralel jaringan A-G dan jalur terlama."""
    jalur_1 = (
        sampel["A"] + sampel["B"] + sampel["D"] + sampel["E"] + sampel["F"] + sampel["G"]
    )
    jalur_2 = sampel["A"] + sampel["C"] + sampel["E"] + sampel["F"] + sampel["G"]
    durasi_total = np.maximum(jalur_1, jalur_2)
    return durasi_total, jalur_1, jalur_2


def simulasi_monte_carlo(df_akt, n_sim=10000, seed=42):
    """Menjalankan simulasi Monte Carlo Beta-PERT dan Triangular dengan default_rng.

    Catatan reproduksibilitas:
    Pengacakan Beta-PERT dan Triangular dilakukan secara bergantian per aktivitas
    menggunakan satu instance np.random.default_rng(seed) sehingga identik dengan
    hasil pada LDT M4 (Python 3.10.16, NumPy 1.26.3, SEED=42).
    """
    rng = np.random.default_rng(seed)
    sampel_beta = {}
    sampel_tri = {}

    for _, row in df_akt.iterrows():
        kode = row["kode"]
        a, m, b = float(row["a"]), float(row["m"]), float(row["b"])
        alpha = 1.0 + 4.0 * (m - a) / (b - a)
        beta_param = 1.0 + 4.0 * (b - m) / (b - a)

        sampel_beta[kode] = a + rng.beta(alpha, beta_param, size=n_sim) * (b - a)
        sampel_tri[kode] = rng.triangular(a, m, b, size=n_sim)

    dur_beta, p1_beta, p2_beta = _hitung_durasi_jalur(sampel_beta)
    dur_tri, p1_tri, p2_tri = _hitung_durasi_jalur(sampel_tri)

    kritis_beta = float(np.mean(p1_beta >= p2_beta) * 100.0)
    kritis_tri = float(np.mean(p1_tri >= p2_tri) * 100.0)

    ringkasan = pd.DataFrame([
        {
            "distribusi": "Beta-PERT",
            "n_sim": n_sim,
            "seed": seed,
            "mean_jam": float(np.mean(dur_beta)),
            "sd_jam": float(np.std(dur_beta, ddof=1)),
            "min_jam": float(np.min(dur_beta)),
            "median_p50_jam": float(np.percentile(dur_beta, 50)),
            "p90_jam": float(np.percentile(dur_beta, 90)),
            "p95_jam": float(np.percentile(dur_beta, 95)),
            "max_jam": float(np.max(dur_beta)),
            "indeks_kekritisan_ABDEFG_persen": kritis_beta,
            "indeks_kekritisan_ACEFG_persen": 100.0 - kritis_beta,
        },
        {
            "distribusi": "Triangular",
            "n_sim": n_sim,
            "seed": seed,
            "mean_jam": float(np.mean(dur_tri)),
            "sd_jam": float(np.std(dur_tri, ddof=1)),
            "min_jam": float(np.min(dur_tri)),
            "median_p50_jam": float(np.percentile(dur_tri, 50)),
            "p90_jam": float(np.percentile(dur_tri, 90)),
            "p95_jam": float(np.percentile(dur_tri, 95)),
            "max_jam": float(np.max(dur_tri)),
            "indeks_kekritisan_ABDEFG_persen": kritis_tri,
            "indeks_kekritisan_ACEFG_persen": 100.0 - kritis_tri,
        },
    ])

    return {
        "durasi_beta": dur_beta,
        "durasi_tri": dur_tri,
        "ringkasan": ringkasan,
        "sampel_beta": sampel_beta,
        "sampel_tri": sampel_tri,
    }


def tabel_perbandingan_peluang(targets, te_proyek, sd_proyek, dur_beta, dur_tri):
    """Membandingkan peluang tepat waktu Normal PERT vs. MC Beta-PERT & Triangular."""
    baris = []
    for t in targets:
        p_norm = float(stats.norm.cdf(t, loc=te_proyek, scale=sd_proyek) * 100.0)
        p_beta = float(np.mean(dur_beta <= t) * 100.0)
        p_tri = float(np.mean(dur_tri <= t) * 100.0)
        baris.append({
            "target_waktu_jam": t,
            "normal_pert_persen": round(p_norm, 2),
            "mc_beta_pert_persen": round(p_beta, 2),
            "mc_triangular_persen": round(p_tri, 2),
            "selisih_norm_vs_beta_pp": round(p_norm - p_beta, 2),
            "selisih_norm_vs_tri_pp": round(p_norm - p_tri, 2),
        })
    return pd.DataFrame(baris)
