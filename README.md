# JagaChat AI — Chatbot Deteksi Pesan Penipuan (Tugas Akhir Modul 14)

Aplikasi web AI Chatbot berbasis **Python (Flask)**, **CSS**, dan **Groq LLM API** untuk mendeteksi dan mengklasifikasikan pesan dari orang asing ke dalam 3 kriteria:
1. **Penipuan**
2. **Mencurigakan**
3. **Aman**

## Video Demo / Presentasi
Tonton demo JagaChat AI (5–8 menit): **[Video Demo & Presentasi](https://drive.google.com/file/d/14m1cBqyPvubyyrcXXEGsaUGj5p7shjaY/view?usp=sharing)**

Tautan yang sama juga tercatat di `demo/video-link.md`.

## Struktur Proyek
- `app.py` — Server web Flask & endpoint API (`/`, `/api/analyze`, `/api/health`)
- `templates/index.html` & `static/style.css` — Antarmuka chatbot web
- `src/prompts.py` — Prompt Governance (`v1.2.0`), Persona, Few-Shot, CoT, & Template (Modul 2–6, 12, 13)
- `src/rag.py` — Mini-RAG berbasis TF-IDF + Cosine Similarity (Modul 7)
- `src/tools.py` — Tool Use inspeksi URL, `.apk`, & permintaan sensitif (Modul 8)
- `src/security.py` — Sanitasi input, deteksi *prompt injection*, validasi output, & `mask_pii()` (Modul 11–12)
- `src/analyzer.py` — Orkestrasi Prompt Chaining, Groq API, Caching, Retry, & Fallback (Modul 6, 13)
- `data/` — `knowledge_base.json` (modus penipuan Indonesia) & `eval_dataset.json` (30 sampel berlabel)
- `prompts/` — Arsip versi prompt (`v1/`, `v2/`, `CHANGELOG.md`)
- `eval/` — `testset.csv`, hasil pengukuran (`results/ab_results.json`), & `regression.md`
- `docs/` — Laporan teknis (`laporan.md`), `security-checklist.md`, `bias-audit.md`, & `cost-estimate.md`
- `demo/` — Tautan video demo & presentasi (`video-link.md`)
- `evaluate.py` — Skrip evaluasi metrik (Accuracy, Precision, Recall, Macro F1) & A/B Testing (Modul 10)
- `tests/test_pipeline.py` — Pengujian otomatis menggunakan Pytest

---

## Cara Menjalankan dari Nol (Untuk Rekan / Peer Reviewer)

**Prasyarat:** Python 3.10+ sudah terpasang di komputer.

1. **Unduh / Clone repositori lalu masuk ke folder proyek:**
   ```bash
   git clone https://github.com/mfrhlisa/capstone-jagachat-ai.git
   cd capstone-jagachat-ai
   ```

2. **Buat virtual environment & instal dependensi:**
   * **Windows (PowerShell / CMD):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\python.exe -m pip install -r requirements.txt
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     .venv/bin/python -m pip install -r requirements.txt
     ```

3. **Siapkan `.env` untuk Groq API Key:**
   Salin `.env.example` menjadi `.env`, lalu isi `GROQ_API_KEY` (bisa dibuat gratis di https://console.groq.com):
   ```powershell
   copy .env.example .env
   ```
   Edit `.env` dan isi:
   ```env
   GROQ_API_KEY=gsk_isi_api_key_groq_anda
   GROQ_MODEL=llama-3.3-70b-versatile
   ```
   *(Catatan: Jika belum punya API key, aplikasi dan `pytest` tetap bisa dijalankan menggunakan mode `heuristic fallback` lokal.)*

4. **Jalankan pengujian otomatis (Pytest):**
   ```powershell
   .venv\Scripts\python.exe -m pytest -v
   ```
   Pastikan seluruh 6 test berstatus `PASSED`.

5. **Jalankan server website:**
   ```powershell
   .venv\Scripts\python.exe app.py
   ```
   Buka browser (Chrome/Edge) dan akses **`http://127.0.0.1:5000`**.

6. **(Opsional) Jalankan evaluasi metrik & A/B Testing (Modul 10):**
   ```powershell
   .venv\Scripts\python.exe evaluate.py --ab
   ```
