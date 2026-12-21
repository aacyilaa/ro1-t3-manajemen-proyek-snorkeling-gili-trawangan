"""Fungsi perhitungan jadwal CPM/PERT dan peluang normal standar."""

from collections import deque
import numpy as np
import pandas as pd
from scipy import stats


def parse_predecessors(pred_str):
    """Mengubah string predecessor (mis. 'C,D') menjadi list kode aktivitas."""
    if pd.isna(pred_str) or str(pred_str).strip() in ("", "-"):
        return []
    return [p.strip() for p in str(pred_str).split(",") if p.strip()]


def urutkan_topologis(df_akt):
    """Mengurutkan aktivitas secara topologis (algoritma Kahn)."""
    nodes = list(df_akt["kode"])
    preds = {r["kode"]: parse_predecessors(r["predecessor"]) for _, r in df_akt.iterrows()}
    succs = {k: [] for k in nodes}
    indeg = {k: len(preds[k]) for k in nodes}

    for k in nodes:
        for p in preds[k]:
            succs[p].append(k)

    q = deque([k for k in nodes if indeg[k] == 0])
    urutan = []
    while q:
        u = q.popleft()
        urutan.append(u)
        for v in succs[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    if len(urutan) != len(nodes):
        raise ValueError("Graf jaringan mengandung siklus sehingga tidak valid untuk CPM/PERT.")
    return urutan, preds, succs


def hitung_pert_cpm(df_akt):
    """Menghitung Te, variansi, simpangan baku, ES, EF, LS, LF, slack, dan jalur kritis."""
    df = df_akt.copy()
    df["te"] = (df["a"] + 4.0 * df["m"] + df["b"]) / 6.0
    df["variansi"] = ((df["b"] - df["a"]) / 6.0) ** 2
    df["sd"] = (df["b"] - df["a"]) / 6.0

    urutan, preds, succs = urutkan_topologis(df)
    te_map = dict(zip(df["kode"], df["te"]))

    # Forward pass
    es, ef = {}, {}
    for u in urutan:
        es[u] = max([ef[p] for p in preds[u]], default=0.0)
        ef[u] = es[u] + te_map[u]

    durasi_proyek = max(ef.values())

    # Backward pass
    ls, lf = {}, {}
    for u in reversed(urutan):
        lf[u] = min([ls[s] for s in succs[u]], default=durasi_proyek)
        ls[u] = lf[u] - te_map[u]

    df["ES"] = df["kode"].map(es)
    df["EF"] = df["kode"].map(ef)
    df["LS"] = df["kode"].map(ls)
    df["LF"] = df["kode"].map(lf)
    df["slack"] = df["LS"] - df["ES"]
    df["kritis"] = np.isclose(df["slack"], 0.0, atol=1e-9)
    df["status_jalur"] = np.where(df["kritis"], "Kritis", "Non-Kritis")

    var_proyek = float(df.loc[df["kritis"], "variansi"].sum())
    sd_proyek = float(np.sqrt(var_proyek))
    jalur_kritis = [u for u in urutan if df.loc[df["kode"] == u, "kritis"].iloc[0]]

    ringkasan = {
        "jalur_kritis": "-".join(jalur_kritis),
        "te_proyek": float(durasi_proyek),
        "variansi_proyek": var_proyek,
        "sd_proyek": sd_proyek,
        "urutan_topologis": urutan,
    }
    return df, ringkasan


def peluang_normal_pert(target_waktu, te_proyek, sd_proyek):
    """Menghitung peluang kumulatif P(T <= target_waktu) dengan aproksimasi normal PERT."""
    z = (target_waktu - te_proyek) / sd_proyek
    return float(stats.norm.cdf(z))
