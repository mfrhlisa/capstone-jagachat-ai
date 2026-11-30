# Perkiraan Biaya & Rancangan Keandalan (Modul 13) — JagaChat AI

## 1. Asumsi Terbuka & Pengukuran Aktual
Berdasarkan eksekusi aktual `evaluate.py --ab` pada 30 sampel menggunakan model `llama-3.3-70b-versatile` (tarif referensi Groq: **\$0.59 / 1M input tokens** dan **\$0.79 / 1M output tokens**):

| Metrik Terukur (30 Sampel) | Mode Baseline (`zeroshot`) | Mode Produksi (`full`) |
| :--- | :---: | :---: |
| **Total Token (30 sampel)** | 41.270 tokens | 79.100 tokens |
| **Rata-rata Token / Pesan** | ~1.376 tokens | ~2.637 tokens |
| **Total Biaya (30 sampel)** | \$0.02705 | \$0.049929 |
| **Rata-rata Biaya / Pesan** | ~\$0.00090 (~Rp 14) | ~\$0.00166 (~Rp 26) |
| **Rata-rata Latensi** | 4.490,8 ms | 10.686,97 ms |

## 2. Proyeksi Biaya Bulanan
* **Asumsi Skala Awal:** 1.000 pengguna aktif, rata-rata 5 pesan/pengguna/bulan = **5.000 pesan/bulan**.
* **Tanpa Cache:** `5.000 × $0.00166` ≈ **\$8.32 / bulan** (~Rp 133.000/bulan, kurs Rp 16.000).
* **Dengan Asumsi 20% Cache Hit (pesan penipuan berulang/viral):** `4.000 × $0.00166` ≈ **\$6.64 / bulan**.

## 3. Rancangan Keandalan
1. **In-Memory SHA-256 Hash Cache:** Pesan identik pada versi prompt & model yang sama mengembalikan hasil cache (`latensi_ms = 1`, biaya `$0`).
2. **Model Fallback (`FALLBACK_GROQ_MODELS`):** Jika model utama gagal/rate-limit, sistem mencoba model cadangan sebelum jatuh ke fallback lokal.
3. **Heuristic Fallback Lokal (`_heuristic_fallback`):** Jika koneksi/API tidak tersedia, sistem tetap mengklasifikasikan indikator berisiko tinggi (`.apk`, OTP, *shortlink*, *prompt injection*) secara deterministik.
4. **Prompt Governance:** Versi prompt terpusat (`PROMPT_VERSION = "v1.2.0"`), tercatat di setiap respons dan `logs/audit.log`, dilengkapi `prompts/CHANGELOG.md` dan `eval/regression.md`.
