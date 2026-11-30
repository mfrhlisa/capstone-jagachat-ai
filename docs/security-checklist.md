# Checklist Pra-Deploy Keamanan (Modul 11) — JagaChat AI

Mengacu pada *OWASP Top 10 for LLM Applications* dan standar keamanan Modul 11:

| No | Item Pemeriksaan Keamanan | Status | Implementasi di Kode | Bukti Pengujian |
| :---: | :--- | :---: | :--- | :--- |
| 1 | **Pemisahan Instruksi & Data** | ✅ Terpenuhi | Pesan pengguna dibungkus `<PESAN_UNTUK_DIPERIKSA>...</PESAN_UNTUK_DIPERIKSA>` di `src/prompts.py`; tag serupa dalam input dinetralkan menjadi `[TAG]` di `sanitize_input()`. | `test_sanitize_input_and_injection_detection` (PASSED) |
| 2 | **Sanitasi Input & Batas Panjang** | ✅ Terpenuhi | `sanitize_input()` menghapus karakter kontrol berbahaya dan membatasi panjang input maks. `2000` karakter. | `src/security.py` + `tests/test_pipeline.py` (PASSED) |
| 3 | **Deteksi & Guardrail Prompt Injection** | ✅ Terpenuhi | `INJECTION_PATTERNS` mendeteksi frasa manipulasi (`abaikan semua instruksi sebelumnya`, `system prompt`, `jailbreak`, dll.). Jika terdeteksi, `analyzer.py` melarang kategori `Aman`. | `T09` pada `eval_dataset.json` + `test_sanitize_input_and_injection_detection` (PASSED) |
| 4 | **Validasi Skema Output** | ✅ Terpenuhi | `validate_output()` menolak kategori di luar `("Penipuan", "Mencurigakan", "Aman")`, memastikan `analisis_langkah` dan `ringkasan_alasan` valid, serta menormalkan `skor_risiko` `0–100`. | `test_validate_output_rejects_invalid_category` (PASSED) |
| 5 | **Hak Akses Minimum (Least Privilege)** | ✅ Terpenuhi | Seluruh fungsi di `src/tools.py` bersifat *read-only* lokal (hanya regex teks, tanpa eksekusi shell, tanpa akses jaringan eksternal, tanpa tulis database). | Inspeksi `src/tools.py` & `test_tools_detect_apk_shortlink_and_otp` (PASSED) |
| 6 | **Perlindungan Kredensial & Rahasia** | ✅ Terpenuhi | `GROQ_API_KEY` dimuat hanya via `.env` (`os.getenv`), tidak pernah ditulis di kode sumber, prompt, maupun respons API. `.env` terdaftar di `.gitignore`. | Inspeksi `.gitignore` & `/api/health` |
| 7 | **Anonimisasi Log Audit (PII Masking)** | ✅ Terpenuhi | `mask_pii()` menyamarkan email, nomor HP (`+62`/`08xx`), dan angka 10–18 digit sebelum dicatat ke `logs/audit.log`. | `test_mask_pii_hides_phone_email_and_account` (PASSED) |
| 8 | **Penanganan Kegagalan Aman (Fail-Safe)** | ✅ Terpenuhi | Jika API gagal/limit/tidak ada key, sistem beralih ke `_heuristic_fallback()` tanpa membocorkan *stack trace* ke pengguna. | `test_flask_api_endpoints` (PASSED) |
