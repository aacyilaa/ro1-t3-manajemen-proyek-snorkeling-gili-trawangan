"""Fungsi analisis sensitivitas cuaca Aktivitas D dan tarif biaya tak langsung."""

import pandas as pd
from src.pert_cpm import hitung_pert_cpm, peluang_normal_pert
from src.lp_crashing import selesaikan_lp_crashing


def sensitivitas_cuaca_d(df_akt, skenario_bD):
    """Menguji dampak perubahan estimasi pesimistis b_D terhadap Te, SD, dan peluang."""
    hasil = []
    for sk in skenario_bD:
        df_tmp = df_akt.copy()
        df_tmp.loc[df_tmp["kode"] == "D", "b"] = float(sk["b_D"])
        df_pert_tmp, ringkasan = hitung_pert_cpm(df_tmp)
        te_d = float(df_pert_tmp.loc[df_pert_tmp["kode"] == "D", "te"].iloc[0])
        p_2225 = peluang_normal_pert(22.25, ringkasan["te_proyek"], ringkasan["sd_proyek"]) * 100.0
        p_2400 = peluang_normal_pert(24.00, ringkasan["te_proyek"], ringkasan["sd_proyek"]) * 100.0
        hasil.append({
            "skenario": sk["label"],
            "delta_persen": sk["delta_persen"],
            "b_D_jam": round(float(sk["b_D"]), 2),
            "te_D_jam": round(te_d, 2),
            "te_proyek_jam": round(ringkasan["te_proyek"], 2),
            "sd_proyek_jam": round(ringkasan["sd_proyek"], 3),
            "peluang_22_25_persen": round(p_2225, 2),
            "peluang_24_00_persen": round(p_2400, 2),
        })
    return pd.DataFrame(hasil)


def sensitivitas_biaya_tak_langsung(df_pert, te_normal, c0, skenario_cind):
    """Menguji pergeseran durasi optimal dan total biaya minimum saat c_ind berubah."""
    hasil = []
    for sk in skenario_cind:
        ci = float(sk["c_ind"])
        sol = selesaikan_lp_crashing(
            df_pert,
            target_durasi=te_normal,
            c0=c0,
            c_ind=ci,
            ikat_target_sama=False,
        )
        hasil.append({
            "skenario": sk["label"],
            "delta_persen": sk["delta_persen"],
            "tarif_c_ind_rb_per_jam": round(ci, 2),
            "durasi_optimal_jam": sol["durasi_optimal_jam"],
            "biaya_langsung_rb": sol["biaya_langsung_rb"],
            "biaya_tak_langsung_rb": sol["biaya_tak_langsung_rb"],
            "total_biaya_minimum_rb": sol["total_biaya_rb"],
            "total_crash_jam": sol["total_crash_jam"],
            "kombinasi_percepatan": sol["aktivitas_dipercepat"],
        })
    return pd.DataFrame(hasil)
