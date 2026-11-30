# Changelog Prompt — JagaChat AI

## [v1.2.0] - 2026-11-29 (Current)
### Ditambahkan / Diubah
- Menambahkan pembungkus tag `<PESAN_UNTUK_DIPERIKSA>` dan penetralan tag di `sanitize_input()` untuk memitigasi *prompt injection* (Modul 11 — menjawab R4).
- Menambahkan instruksi eksplisit keadilan bahasa daerah (Sunda, Jawa) dan gaya bahasa informal agar tidak memicu *false positive* (Modul 12).
- Menambahkan field `modus` dan `sitasi_modus` pada skema JSON keluaran untuk keterlacakan RAG (Modul 7 — menjawab R1 & R5).
- Menambahkan model fallback (`FALLBACK_GROQ_MODELS`) dan *heuristic fallback* lokal di `src/analyzer.py` (Modul 6 & 13 — menjawab R4).

## [v1.1.0] - 2026-11-25
### Ditambahkan / Diubah
- Menambahkan 3 contoh Few-Shot selang-seling (`Aman` → `Penipuan` → `Mencurigakan`) dan instruksi 3 langkah Chain-of-Thought (Modul 3 & 4 — menjawab R2 & R3).
- Mengintegrasikan konteks Mini-RAG (`src/rag.py`) dan temuan alat inspeksi URL/`.apk`/OTP (`src/tools.py`).

## [v1.0.0] - 2026-11-20 (Baseline)
### Awal
- Prompt *zero-shot* dasar tanpa Few-Shot, tanpa RAG, dan tanpa delimiter keamanan.
