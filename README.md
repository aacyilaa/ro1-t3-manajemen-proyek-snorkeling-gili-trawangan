# ro1-t3-manajemen-proyek-snorkeling-gili-trawangan
Kode Python analisis akurasi PERT vs. simulasi Monte Carlo (10.000 replikasi) dan optimasi LP Project Crashing untuk penataan layanan snorkeling trip di Gili Trawangan (Riset Operasi 1 - Topik T3, Prodi Matematika FMIPA Universitas Mataram).
# Analisis Akurasi Aproksimasi Normal PERT vs. Simulasi Monte Carlo dan Optimasi Biaya–Waktu LP Project Crashing pada Penataan Layanan Snorkeling Trip di Gili Trawangan

Repositori ini berisi implementasi komputasi Python, data parameter, dan keluaran visualisasi untuk **Proyek Final Poster Riset Operasi 1 (Tahun 2026)**, Program Studi Matematika, Universitas Mataram.

- **Topik:** [T3] Manajemen Proyek
- **Kelompok:** T3-02
- **Konteks Studi:** Penataan operasional layanan *snorkeling trip* harian (aktivitas `A`–`G`) di kawasan Taman Wisata Perairan (TWP) Gili Matra (Gili Trawangan).

## Anggota Kelompok & Pembagian Peran

| No | Nama Lengkap | NIM | Peran Utama | Kontribusi |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Alifia Cahyani | G1D02510001 | Perumusan masalah & pertanyaan penelitian, formulasi matematis CPM/PERT dan LP *Project Crashing*, hitungan manual verifikasi silang (Lampiran A), penulisan LDT Bab 1–6 & Bab 14, serta desain Poster A2. | 50% |
| 2 | Atsila Sulafa Farras | G1D02510002 | Implementasi skrip `main.py`, menjalankan simulasi Monte Carlo (`10.000` replikasi) dan solver LP HiGHS, analisis sensitivitas, grafik Matplotlib `300 dpi`, penulisan LDT Bab 7–13, serta berkas administrasi M3. | 50% |

## Metode & Eksperimen

1. **CPM & PERT Analitik:** Penentuan lintasan kritis, waktu harapan ($T_e$), *float*, variansi, serta probabilitas penyelesaian menggunakan aproksimasi distribusi Normal.
2. **Simulasi Monte Carlo:** `N = 10.000` replikasi dengan *seed* tetap `SEED = 42` (`numpy.random.default_rng(seed=42)`) menggunakan distribusi **Beta-PERT** dan **Triangular** pada `7` target durasi (`20,00` s.d. `25,00` jam).
3. **LP Project Crashing:** Pemodelan biaya–waktu linier yang diselesaikan dengan solver **HiGHS** (`scipy.optimize.linprog`) pada `8` target durasi (`22,25` s.d. `16,50` jam) dengan biaya tetap $B_0 = \text{Rp}2.500{,}00\text{ ribu}$ dan biaya tidak langsung $c_{\text{ind}} = \text{Rp}140{,}00\text{ ribu/jam}$.
4. **Analisis Sensitivitas:** Pergeseran parameter $\pm 20\%$ terhadap waktu pesimistis aktivitas D ($b_D$: `7,20`–`10,80` jam) dan tarif biaya tidak langsung ($c_{\text{ind}}$: `Rp112,00` dan `Rp168,00` ribu/jam).

## Ringkasan Hasil Utama

- **Jalur Kritis:** `A–B–D–E–F–G` dengan $T_e = 22{,}25$ jam, total variansi `2,5625` jam² (dibulatkan `2,562` jam² pada tabel LDT), simpangan baku `1,601` jam (`1,6008` jam eksak), dan *float* aktivitas non-kritis `C` sebesar `7,05` jam.
- **PERT vs. Monte Carlo (Beta-PERT):** Selisih probabilitas (Normal PERT dikurangi Beta-PERT) berkisar antara `-3,11` hingga `+1,63` poin persentase (contoh: pada `22,25` jam sebesar `50,00%` vs. `51,77%`; pada `24,00` jam sebesar `86,29%` vs. `84,66%`).
- **Optimasi LP Project Crashing:** Dari jadwal normal `22,25` jam dengan biaya total `Rp5.615,00 ribu`, diperoleh titik optimum global pada **`19,75` jam** dengan biaya total **`Rp5.530,00 ribu`** (penghematan **`Rp85,00 ribu`**) melalui percepatan aktivitas `B` (`1,00` jam), `E` (`1,00` jam), dan `G` (`0,50` jam).
- **Catatan Batas Durasi:** Nilai `16,50` jam adalah batas bawah rentang uji LP; batas tercepat teoretis jika seluruh jalur kritis dipercepat penuh adalah `15,75` jam (`Rp5.705,00 ribu`).

## Struktur Repositori

```text
ro1-t3-manajemen-proyek-snorkeling-gili-trawangan/
├── data/               # Parameter aktivitas proyek (A–G)
├── src/                # Fungsi pembantu komputasi CPM/PERT, simulasi, dan optimasi
├── hasil/              # Tabel keluaran CSV dan grafik PNG 300 dpi
├── main.py             # Skrip utama untuk menjalankan seluruh eksperimen
├── requirements.txt    # Daftar versi pustaka Python
└── README.md           # Dokumentasi repositori dan panduan reproduksi
```

## Lingkungan & Cara Menjalankan

Pengujian pada LDT menggunakan **Python `3.10.16`** dengan pustaka yang tercatat di `requirements.txt` (waktu eksekusi `2,60` detik pada perangkat uji).

```bash
# 1. Klon repositori
git clone [https://github.com/aacyilaa/ro1-t3-manajemen-proyek-snorkeling-gili-trawangan.git](https://github.com/aacyilaa/ro1-t3-manajemen-proyek-snorkeling-gili-trawangan.git)
cd ro1-t3-manajemen-proyek-snorkeling-gili-trawangan

# 2. (Opsional) Buat dan aktifkan virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Jalankan seluruh perhitungan dan pembuatan grafik
python main.py
```

Seluruh tabel keluaran (`CSV`) dan grafik (`PNG 300 dpi`) disimpan di dalam folder `hasil/`.

## Rujukan Utama

- Hillier, F. S., & Lieberman, G. J. (2021). *Introduction to Operations Research* (11th ed.). McGraw-Hill Education.
- Keputusan Menteri Kelautan dan Perikanan Nomor 57/KEPMEN-KP/2014 Tahun 2014 tentang Rencana Pengelolaan dan Zonasi Taman Wisata Perairan Pulau Gili Ayer, Gili Meno dan Gili Trawangan di Provinsi Nusa Tenggara Barat Tahun 2014–2034.
- Van Slyke, R. M. (1963). Letter to the Editor—Monte Carlo Methods and the PERT Problem. *Operations Research*, 11(5), 839–860. https://doi.org/10.1287/opre.11.5.839
