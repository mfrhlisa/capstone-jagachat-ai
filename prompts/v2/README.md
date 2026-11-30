# Prompt v1.2.0 (Production Pipeline — `src/prompts.py`)

Versi aktif yang digunakan pada `src/prompts.py` (`PROMPT_VERSION = "v1.2.0"`):
- **Persona & Role (Modul 5):** Analis Keamanan Digital & Anti-Penipuan untuk masyarakat umum Indonesia.
- **Few-Shot Terkurasi (Modul 3):** 3 contoh seimbang dengan urutan selang-seling (`Aman` -> `Penipuan` -> `Mencurigakan`).
- **Chain-of-Thought (Modul 4):** 3 langkah penalaran wajib (`Identitas & Konteks`, `Tautan & Lampiran`, `Urgensi & Permintaan Sensitif`).
- **Template & Chaining (Modul 6):** Alur Extract (Tools + RAG) -> Transform (Groq LLM, `temperature=0.1`) -> Validate & Fallback.
- **Pemisahan Data (Modul 11):** Pembungkus `<PESAN_UNTUK_DIPERIKSA>...</PESAN_UNTUK_DIPERIKSA>`.
- **Mitigasi Bias (Modul 12):** Aturan eksplisit agar bahasa daerah/informal tidak otomatis dianggap berisiko.
