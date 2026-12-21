"""Fungsi pembuatan grafik resolusi tinggi (300 dpi) untuk folder hasil/."""

import os
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# Palet warna bernuansa bahari Gili Trawangan
WARNA_NAVY = "#0B4F6C"
WARNA_TEAL = "#14919B"
WARNA_CORAL = "#E07A5F"
WARNA_GOLD = "#D97706"
WARNA_SLATE = "#4A5568"
WARNA_SOFT_TEAL = "#7CC6C8"


def _fmt_id(val, dec=2):
    """Format angka desimal ke gaya Indonesia (koma)."""
    return f"{val:,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _atur_gaya():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "grid.color": "#CBD5E1",
        "grid.alpha": 0.45,
        "grid.linestyle": "--",
        "figure.facecolor": "white",
        "axes.facecolor": "#FAFDFE",
    })


def plot_pert_vs_montecarlo(dur_beta, dur_tri, df_banding, te_cp, sd_cp, output_path):
    """Gambar 1: Histogram Beta-PERT vs Kurva Normal PERT & CDF peluang tepat waktu."""
    _atur_gaya()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.8, 5.2), gridspec_kw={"width_ratios": [1.15, 1.05]}
    )

    # Panel kiri: Density histogram + PDF Normal PERT + KDE Triangular
    ax1.hist(
        dur_beta,
        bins=42,
        density=True,
        color=WARNA_SOFT_TEAL,
        edgecolor=WARNA_NAVY,
        linewidth=0.35,
        alpha=0.72,
        label="MC Beta-PERT (n = 10.000)",
    )
    x_min = min(dur_beta.min(), te_cp - 3.5 * sd_cp)
    x_max = max(dur_tri.max(), te_cp + 4.0 * sd_cp)
    x_grid = np.linspace(x_min, x_max, 400)
    ax1.plot(
        x_grid,
        stats.norm.pdf(x_grid, loc=te_cp, scale=sd_cp),
        color=WARNA_CORAL,
        linewidth=2.3,
        label="Aproksimasi Normal PERT",
    )
    kde_tri = stats.gaussian_kde(dur_tri)
    ax1.plot(
        x_grid,
        kde_tri(x_grid),
        color=WARNA_SLATE,
        linewidth=1.8,
        linestyle="--",
        label="MC Triangular (KDE, n = 10.000)",
    )

    p90 = np.percentile(dur_beta, 90)
    p95 = np.percentile(dur_beta, 95)
    ax1.axvline(te_cp, color=WARNA_NAVY, linestyle=":", linewidth=1.6,
                label=f"Te = {_fmt_id(te_cp, 2)} jam")
    ax1.axvline(24.0, color=WARNA_GOLD, linestyle="-.", linewidth=1.5,
                label="Target 24,00 jam")

    info_box = (
        f"MC Beta-PERT (seed=42)\n"
        f"Rata-rata : {_fmt_id(dur_beta.mean(), 2)} jam\n"
        f"Simp. baku: {_fmt_id(dur_beta.std(ddof=1), 2)} jam\n"
        f"P90       : {_fmt_id(p90, 2)} jam\n"
        f"P95       : {_fmt_id(p95, 2)} jam"
    )
    ax1.text(
        0.97, 0.96, info_box,
        transform=ax1.transAxes,
        fontsize=8.2,
        va="top", ha="right",
        family="monospace",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#CBD5E1", alpha=0.95),
    )

    ax1.set_title("Distribusi Durasi Proyek (n = 10.000)")
    ax1.set_xlabel("Total Durasi Proyek (jam)")
    ax1.set_ylabel("Kepadatan Peluang")
    ax1.set_xlim(16.0, 30.0)
    ax1.set_ylim(0.0, 0.305)
    ax1.grid(True, axis="y")
    ax1.legend(loc="upper left", fontsize=7.9, frameon=True, facecolor="white", edgecolor="#E2E8F0")

    # Panel kanan: Kurva peluang tepat waktu (7 target waktu)
    t_vals = df_banding["target_waktu_jam"].to_numpy()
    ax2.plot(
        t_vals, df_banding["normal_pert_persen"],
        marker="o", linewidth=2.2, color=WARNA_CORAL, label="Normal PERT"
    )
    ax2.plot(
        t_vals, df_banding["mc_beta_pert_persen"],
        marker="s", linewidth=2.2, color=WARNA_NAVY, label="MC Beta-PERT"
    )
    ax2.plot(
        t_vals, df_banding["mc_triangular_persen"],
        marker="^", linewidth=1.8, linestyle="--", color=WARNA_SLATE, label="MC Triangular"
    )

    row_24 = df_banding[np.isclose(df_banding["target_waktu_jam"], 24.00)].iloc[0]
    ax2.annotate(
        f"Selisih +1,63 pp\n({_fmt_id(row_24['normal_pert_persen'], 2)}% vs {_fmt_id(row_24['mc_beta_pert_persen'], 2)}%)",
        xy=(24.0, row_24["normal_pert_persen"]),
        xytext=(21.75, 91.5),
        fontsize=8.0,
        color=WARNA_NAVY,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF8F1", edgecolor=WARNA_GOLD, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=WARNA_GOLD, lw=1.25),
    )

    ax2.set_title("Peluang Selesai Tepat Waktu pada 7 Target")
    ax2.set_xlabel("Target Waktu Proyek (jam)")
    ax2.set_ylabel("Peluang Selesai Tepat Waktu (%)")
    # Gunakan indeks merata agar label 22,00 dan 22,25 tidak tumpang tindih
    ax2.set_xticks([20.0, 21.0, 22.0, 22.25, 23.0, 24.0, 25.0])
    tick_labels = ["20,00", "21,00", "22,00", "22,25", "23,00", "24,00", "25,00"]
    ax2.set_xticklabels(tick_labels, rotation=32, ha="right", fontsize=8.0)
    # Sedikit geser vertikal label 22,25 agar sangat jelas
    ax2.get_xticklabels()[3].set_y(-0.04)
    ax2.set_ylim(0, 106)
    ax2.grid(True)
    ax2.legend(loc="lower right", fontsize=8.3, frameon=True, facecolor="white", edgecolor="#E2E8F0")

    fig.suptitle(
        "Perbandingan Aproksimasi Normal PERT vs. Simulasi Monte Carlo — Snorkeling Trip Gili Trawangan",
        fontsize=12.5, fontweight="bold", color=WARNA_NAVY, y=1.01
    )
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_kurva_tradeoff_crashing(df_kurva, output_path):
    """Gambar 2: Kurva trade-off biaya-waktu LP Project Crashing (titik optimum 19,75 jam)."""
    _atur_gaya()
    df_plot = df_kurva.sort_values("target_durasi_jam").reset_index(drop=True)
    t_vals = df_plot["target_durasi_jam"].to_numpy()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.8, 5.2), gridspec_kw={"width_ratios": [1.1, 1.0]}
    )

    # Panel kiri: Total biaya
    ax1.plot(
        t_vals, df_plot["total_biaya_rb"],
        color=WARNA_NAVY, marker="o", linewidth=2.5, markersize=7, label="Total Biaya (Rp ribu)"
    )
    opt_row = df_plot.loc[df_plot["optimum_global"]].iloc[0]
    norm_row = df_plot.loc[np.isclose(df_plot["target_durasi_jam"], 22.25)].iloc[0]

    ax1.scatter(
        [opt_row["target_durasi_jam"]], [opt_row["total_biaya_rb"]],
        color=WARNA_GOLD, s=230, zorder=5, marker="*", edgecolor="#78350F", linewidth=0.8,
        label="Optimum Global (19,75 jam)"
    )
    ax1.annotate(
        f"Optimum Global\n19,75 jam | Rp{_fmt_id(opt_row['total_biaya_rb'], 2)} rb\n(Hemat Rp85,00 rb)",
        xy=(opt_row["target_durasi_jam"], opt_row["total_biaya_rb"]),
        xytext=(18.30, 5595),
        fontsize=8.3,
        fontweight="bold",
        color="#78350F",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FFFBEB", edgecolor=WARNA_GOLD, lw=1.1),
        arrowprops=dict(arrowstyle="->", color=WARNA_GOLD, lw=1.3),
    )
    ax1.annotate(
        f"Normal\nRp{_fmt_id(norm_row['total_biaya_rb'], 2)} rb",
        xy=(norm_row["target_durasi_jam"], norm_row["total_biaya_rb"]),
        xytext=(21.10, 5642),
        fontsize=8.1,
        color=WARNA_NAVY,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#CBD5E1", alpha=0.92),
        arrowprops=dict(arrowstyle="->", color=WARNA_NAVY, lw=1.05),
    )

    ax1.set_title("Total Biaya Proyek vs. Target Durasi")
    ax1.set_xlabel("Target Durasi Proyek (jam)")
    ax1.set_ylabel("Total Biaya (Rp ribu)")
    ax1.set_xticks(t_vals)
    ax1.set_xticklabels([_fmt_id(x, 2) for x in t_vals], rotation=35, ha="right", fontsize=8.0)
    ax1.get_xticklabels()[4].set_y(-0.04)  # 19,75 sedikit turun agar tidak mepet 19,50
    ax1.set_ylim(5505, 5675)
    ax1.grid(True)
    ax1.legend(loc="lower left", fontsize=8.2, frameon=True, facecolor="white", edgecolor="#E2E8F0")

    # Panel kanan: Komponen Biaya Langsung vs Biaya Tak Langsung
    ax2.plot(
        t_vals, df_plot["biaya_langsung_rb"],
        color=WARNA_CORAL, marker="s", linewidth=2.2, label="Biaya Langsung"
    )
    ax2.plot(
        t_vals, df_plot["biaya_tak_langsung_rb"],
        color=WARNA_TEAL, marker="^", linewidth=2.2, label="Biaya Tak Langsung"
    )
    ax2.axvline(opt_row["target_durasi_jam"], color=WARNA_GOLD, linestyle="--", linewidth=1.4,
                label="Titik Optimum (19,75 jam)")
    ax2.scatter([opt_row["target_durasi_jam"]], [opt_row["biaya_langsung_rb"]],
                color=WARNA_GOLD, s=75, zorder=5, edgecolor="#78350F", linewidth=0.7)
    ax2.annotate(
        "Perpotongan\nRp2.765,00 rb",
        xy=(opt_row["target_durasi_jam"], opt_row["biaya_langsung_rb"]),
        xytext=(18.60, 2320),
        fontsize=8.0,
        color="#78350F",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFBEB", edgecolor=WARNA_GOLD, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=WARNA_GOLD, lw=1.2),
    )

    ax2.set_title("Rincian Biaya Langsung vs. Tak Langsung")
    ax2.set_xlabel("Target Durasi Proyek (jam)")
    ax2.set_ylabel("Komponen Biaya (Rp ribu)")
    ax2.set_xticks(t_vals)
    ax2.set_xticklabels([_fmt_id(x, 2) for x in t_vals], rotation=35, ha="right", fontsize=8.0)
    ax2.get_xticklabels()[4].set_y(-0.04)
    ax2.set_ylim(2150, 3550)
    ax2.grid(True)
    ax2.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white", edgecolor="#E2E8F0")

    fig.suptitle(
        "Kurva Trade-Off Biaya–Waktu LP Project Crashing (c₀ = Rp2.500 rb; c_ind = Rp140 rb/jam)",
        fontsize=12.4, fontweight="bold", color=WARNA_NAVY, y=1.01
    )
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_sensitivitas_cuaca_d(df_sens_bd, output_path):
    """Gambar 3: Dampak variasi b_D (cuaca laut Aktivitas D) terhadap peluang selesai."""
    _atur_gaya()
    b_vals = df_sens_bd["b_D_jam"].to_numpy()
    labels_x = [
        f"{int(d):+d}%\n({_fmt_id(b, 2)} jam)" if d != 0 else f"Baseline\n({_fmt_id(b, 2)} jam)"
        for d, b in zip(df_sens_bd["delta_persen"], b_vals)
    ]
    x_pos = np.arange(len(b_vals))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.4, 5.0), gridspec_kw={"width_ratios": [1.18, 0.92]}
    )

    # Panel kiri: Peluang T<=22,25 dan T<=24,00
    w = 0.37
    bars_24 = ax1.bar(
        x_pos - w / 2 - 0.015, df_sens_bd["peluang_24_00_persen"], width=w,
        color=WARNA_NAVY, edgecolor="white", label="P(T ≤ 24,00 jam)"
    )
    bars_2225 = ax1.bar(
        x_pos + w / 2 + 0.015, df_sens_bd["peluang_22_25_persen"], width=w,
        color=WARNA_CORAL, edgecolor="white", label="P(T ≤ 22,25 jam)"
    )
    for b in bars_24:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 1.3, f"{_fmt_id(h, 2)}%",
                 ha="center", va="bottom", fontsize=7.3, fontweight="bold", color=WARNA_NAVY)
    for b in bars_2225:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 1.3, f"{_fmt_id(h, 2)}%",
                 ha="center", va="bottom", fontsize=7.3, fontweight="bold", color=WARNA_CORAL)

    ax1.set_title("Peluang Selesai Tepat Waktu vs. Skenario Cuaca D")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(labels_x, fontsize=8.3)
    ax1.set_xlabel("Variasi Waktu Pesimistis Aktivitas D (b_D)")
    ax1.set_ylabel("Peluang Normal PERT (%)")
    ax1.set_ylim(0, 108)
    ax1.grid(True, axis="y")
    ax1.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", edgecolor="#E2E8F0")

    # Panel kanan: Pergeseran Te proyek & SD proyek
    ax2.plot(x_pos, df_sens_bd["te_proyek_jam"], marker="o", linewidth=2.3,
             color=WARNA_TEAL, label="Te Proyek (jam)")
    ax2.set_ylabel("Waktu Harapan Proyek Te (jam)", color=WARNA_TEAL)
    ax2.tick_params(axis="y", labelcolor=WARNA_TEAL)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(labels_x, fontsize=8.1)
    ax2.set_xlabel("Variasi Waktu Pesimistis Aktivitas D (b_D)")
    ax2.set_xlim(-0.48, 4.48)
    ax2.set_ylim(21.75, 22.75)
    ax2.grid(True)

    for xi, yi in zip(x_pos, df_sens_bd["te_proyek_jam"]):
        ax2.text(xi, yi + 0.045, _fmt_id(yi, 2), ha="center", va="bottom",
                 fontsize=7.8, color=WARNA_TEAL, fontweight="bold")

    ax2_r = ax2.twinx()
    ax2_r.plot(x_pos, df_sens_bd["sd_proyek_jam"], marker="s", linestyle="--", linewidth=2.0,
               color=WARNA_GOLD, label="Simpangan Baku σ (jam)")
    ax2_r.set_ylabel("Simpangan Baku Proyek σ (jam)", color=WARNA_GOLD)
    ax2_r.tick_params(axis="y", labelcolor=WARNA_GOLD)
    ax2_r.set_ylim(1.30, 1.95)
    ax2_r.spines["right"].set_color(WARNA_GOLD)

    lines1, labs1 = ax2.get_legend_handles_labels()
    lines2, labs2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labs1 + labs2, loc="upper left", fontsize=8.0,
               frameon=True, facecolor="white", edgecolor="#E2E8F0")
    ax2.set_title("Pergeseran Te dan σ Proyek")

    fig.suptitle(
        "Dampak Variasi Estimasi Pesimistis Cuaca Aktivitas D (b_D = 7,20–10,80 jam)",
        fontsize=12.2, fontweight="bold", color=WARNA_NAVY, y=1.01
    )
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
