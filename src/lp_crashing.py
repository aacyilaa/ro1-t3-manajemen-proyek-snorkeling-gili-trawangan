"""Fungsi optimasi biaya-waktu LP Project Crashing menggunakan SciPy HiGHS."""

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from src.pert_cpm import parse_predecessors


def selesaikan_lp_crashing(df_pert, target_durasi, c0, c_ind, ikat_target_sama=True):
    """Menyelesaikan LP Project Crashing untuk meminimumkan total biaya proyek.

    Variabel keputusan:
      - x[0..n-1]       : ES_i (waktu mulai paling cepat aktivitas i)
      - x[n]            : T_proj (durasi penyelesaian proyek)
      - x[n+1..2n]      : y_i (durasi percepatan/crash aktivitas i)
    """
    nodes = list(df_pert["kode"])
    n = len(nodes)
    idx = {k: i for i, k in enumerate(nodes)}
    te_vals = df_pert["te"].to_numpy(dtype=float)
    max_crash = df_pert["max_crash"].to_numpy(dtype=float)
    cost_slope = df_pert["cost_slope"].to_numpy(dtype=float)

    edges = []
    for _, row in df_pert.iterrows():
        for p in parse_predecessors(row["predecessor"]):
            edges.append((p, row["kode"]))

    num_vars = 2 * n + 1
    obj = np.zeros(num_vars)
    obj[n] = c_ind
    obj[n + 1:] = cost_slope

    a_ub = []
    b_ub = []

    # Kendala urutan kerja: ES_u + (te_u - y_u) <= ES_v
    for u, v in edges:
        baris = np.zeros(num_vars)
        baris[idx[u]] = 1.0
        baris[idx[v]] = -1.0
        baris[n + 1 + idx[u]] = -1.0
        a_ub.append(baris)
        b_ub.append(-te_vals[idx[u]])

    # Kendala selesai proyek: ES_i + (te_i - y_i) <= T_proj
    for i in range(n):
        baris = np.zeros(num_vars)
        baris[i] = 1.0
        baris[n] = -1.0
        baris[n + 1 + i] = -1.0
        a_ub.append(baris)
        b_ub.append(-te_vals[i])

    bounds = [(0.0, None)] * n
    if ikat_target_sama:
        bounds.append((float(target_durasi), float(target_durasi)))
    else:
        bounds.append((0.0, float(target_durasi)))

    for i in range(n):
        bounds.append((0.0, float(max_crash[i])))

    res = linprog(
        c=obj,
        A_ub=np.array(a_ub),
        b_ub=np.array(b_ub),
        bounds=bounds,
        method="highs",
    )
    if not res.success:
        raise RuntimeError(f"Optimasi LP gagal pada target {target_durasi} jam: {res.message}")

    t_opt = float(res.x[n])
    crash_vals = np.where(res.x[n + 1:] > 1e-8, res.x[n + 1:], 0.0)
    biaya_langsung = float(c0 + np.sum(crash_vals * cost_slope))
    biaya_tak_langsung = float(c_ind * t_opt)
    total_biaya = biaya_langsung + biaya_tak_langsung

    detail = {
        nodes[i]: round(float(crash_vals[i]), 4)
        for i in range(n)
        if crash_vals[i] > 1e-6
    }
    ringkas_teks = (
        "Tidak ada (Jadwal Normal)"
        if not detail
        else "; ".join(f"{k}: {v:.2f}" for k, v in detail.items()) + " jam"
    )

    return {
        "target_durasi_jam": round(float(target_durasi), 2),
        "durasi_optimal_jam": round(t_opt, 2),
        "biaya_langsung_rb": round(biaya_langsung, 2),
        "biaya_tak_langsung_rb": round(biaya_tak_langsung, 2),
        "total_biaya_rb": round(total_biaya, 2),
        "total_crash_jam": round(float(np.sum(crash_vals)), 2),
        "aktivitas_dipercepat": ringkas_teks,
        "detail_crash": detail,
    }


def kurva_tradeoff_biaya_waktu(df_pert, daftar_target, c0, c_ind):
    """Menyusun tabel kurva trade-off biaya-waktu untuk beberapa target durasi."""
    hasil = []
    for t in daftar_target:
        sol = selesaikan_lp_crashing(df_pert, t, c0=c0, c_ind=c_ind, ikat_target_sama=True)
        hasil.append({
            "target_durasi_jam": sol["target_durasi_jam"],
            "biaya_langsung_rb": sol["biaya_langsung_rb"],
            "biaya_tak_langsung_rb": sol["biaya_tak_langsung_rb"],
            "total_biaya_rb": sol["total_biaya_rb"],
            "total_crash_jam": sol["total_crash_jam"],
            "aktivitas_dipercepat": sol["aktivitas_dipercepat"],
        })
    df_kurva = pd.DataFrame(hasil)
    idx_min = df_kurva["total_biaya_rb"].idxmin()
    df_kurva["optimum_global"] = False
    df_kurva.loc[idx_min, "optimum_global"] = True
    return df_kurva
