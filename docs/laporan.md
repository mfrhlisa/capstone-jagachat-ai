# Laporan Teknis Capstone Project (Modul 14)
**JagaChat AI: Chatbot Deteksi Pesan Penipuan Digital Berbasis Groq LLM**  
Disusun oleh: Maghfiroh Lisabiliana (`4524210040`) — Teknik Informatika, Universitas Pancasila

---

## 1. Ringkasan Eksekutif
Penipuan digital melalui WhatsApp, SMS, dan Telegram—seperti penyebaran file `.apk` berbahaya berkedok resi kurir, *phishing* OTP/PIN perbankan, dan *task scam*—menimbulkan kerugian finansial langsung bagi masyarakat umum di Indonesia. **JagaChat AI** adalah aplikasi web chatbot berbasis Python (Flask) dan Groq LLM (`llama-3.3-70b-versatile`) yang memindai pesan dari pengirim tidak dikenal dan mengklasifikasikannya ke dalam tiga kategori (**Penipuan**, **Mencurigakan**, atau **Aman**) beserta skor risiko, langkah penalaran, sitasi modus, dan saran tindakan.

Hasil pengujian otomatis (`pytest`) menunjukkan **6/6 pengujian lulus (100%)**. Pada evaluasi A/B menggunakan 30 sampel uji berimbang (`eval_dataset.json`), pipeline penuh (*Few-Shot + Chain-of-Thought + Persona + Chaining + RAG + Tool Use*) mencapai **Accuracy 90,00%** dan **Macro F1 89,77%**, meningkat dari baseline *zero-shot* (**Accuracy 86,67%**, **Macro F1 86,11%**), dengan **0 false positive** pada pesan `Aman` termasuk bahasa daerah Sunda dan Jawa.

---

## 2. Masalah dan Konteks
* **Pihak Terdampak:** Masyarakat umum pengguna WhatsApp/SMS/Telegram di Indonesia (termasuk pelajar, pekerja, dan orang tua) yang menerima pesan dari nomor asing.
* **Mengapa Penting:** Pelaku menggunakan rekayasa sosial (*social engineering*) berupa urgensi palsu, iming-iming hadiah/komisi, dan lampiran `.apk` pencuri SMS OTP. Korban sering panik dan langsung mengklik tautan sebelum memverifikasi kebenarannya.
* **Situasi Saat Ini:** Masyarakat mengandalkan pengecekan manual atau bertanya ke kerabat yang belum tentu memahami pola *phishing* terbaru, sehingga diperlukan alat bantu deteksi awal yang cepat, jelas alasannya, dan tidak menggantikan verifikasi resmi.

---

## 3. Kebutuhan Sistem (Kode R1 – R7)
Berikut kebutuhan sistem tanpa mengaitkannya dengan teknik tertentu:
* **R1 (Akurasi fakta atas informasi internal/mutakhir):** Sistem harus mengenali pola modus penipuan digital terkini di Indonesia secara akurat berdasarkan basis pengetahuan modus yang terverifikasi.
* **R2 (Konsistensi format keluaran):** Setiap analisis harus menghasilkan struktur data yang seragam (kategori, skor risiko 0–100, langkah analisis, ringkasan, dan saran tindakan) agar antarmuka web dapat merendernya tanpa error.
* **R3 (Penalaran bertahap pada kasus berbelit):** Sistem harus menguraikan indikator identitas pengirim, tautan/lampiran, dan permintaan sensitif secara bertahap pada pesan yang ambigu atau mengandung upaya manipulasi.
* **R4 (Keandalan jawaban & ketahanan):** Variasi jawaban antar-panggilan harus ditekan seminimal mungkin, serta sistem tetap aman terhadap input manipulatif dan tetap berfungsi saat API terganggu.
* **R5 (Sitasi sumber yang dapat ditelusuri):** Setiap klasifikasi berisiko harus menyertakan referensi ID modus yang dapat ditelusuri oleh pengguna.
* **R6 (Latensi rendah):** Pesan yang identik atau berulang harus dapat dijawab dengan cepat tanpa mengulang proses inferensi berat.
* **R7 (Tindakan pada sistem/alat lain):** Sistem harus mampu mengekstrak dan memeriksa indikator teknis (URL, *shortlink*, ekstensi `.apk`, pola OTP/transfer) sebelum merangkum keputusan akhir.

---

## 4. Rancangan Solusi
### A. Teknik Terpilih, Kebutuhan yang Dijawab, & Dampak Jika Dihapus
| Teknik (Sumber) | Kebutuhan yang Dijawab | Apa yang Terjadi Jika Teknik Ini Dihapus? |
| :--- | :--- | :--- |
| **Few-Shot Terkurasi (Modul 3)** | **R2, R4** | Format JSON dan batas antara `Penipuan` vs `Mencurigakan` menjadi kurang konsisten; baseline *zero-shot* terbukti turun ke Macro F1 `86,11%` (recall `Mencurigakan` turun dari `70%` ke `60%`). |
| **Chain-of-Thought (Modul 4)** | **R3, R4** | Model langsung menebak label tanpa memeriksa identitas, tautan, dan urgensi secara berurutan, sehingga transparansi alasan untuk pengguna hilang. |
| **Persona & Role Prompting (Modul 5)** | **R2, R4** | Nada penjelasan berisiko terlalu teknis atau menakut-nakuti, serta tidak ada penekanan aturan anti-bias dan *disclaimer* awal. |
| **Templating & Prompt Chaining (Modul 6)** | **R2, R4, R6** | Tidak ada pemisahan tahap *Extract → Transform → Validate*, validasi skema JSON, *retry*, dan *heuristic fallback* saat API gagal. |
| **Retrieval-Augmented Generation / RAG (Modul 7)** | **R1, R5** | Sistem kehilangan sitasi modus (`KB-01` s.d. `KB-07`) dan hanya bergantung pada memori pra-latih model. |
| **Function Calling / Tool Use (Modul 8)** | **R1, R7** | Ekstraksi deterministik file `.apk`, *shortlink* (`bit.ly`, `s.id`), dan pola kata kunci OTP/transfer menjadi tidak terjamin. |

### B. Teknik yang Sengaja Tidak Dipakai
* **Multimodal (Modul 9):** Sengaja **tidak dipakai** pada versi ini karena fokus utama kasus adalah teks pesan singkat yang disalin pengguna, dan penambahan pemrosesan gambar/OCR akan meningkatkan latensi (`R6`) serta biaya token tanpa data uji gambar tervalidasi.
* **Alur Agentik Otonom Multi-Langkah:** Sengaja **tidak dipakai** untuk menjaga prinsip *least privilege* dan latensi rendah; pemeriksaan alat cukup berjalan satu tahap secara deterministik (*read-only*).

---

## 5. Implementasi
* **Arsitektur:** Flask Web App (`app.py`) → `sanitize_input()` (`src/security.py`) → SHA-256 Cache → Tahap Extract (`src/tools.py` + `src/rag.py`) → Tahap Transform (`src/prompts.py` + Groq `llama-3.3-70b-versatile`, `temperature=0.1`) → `validate_output()` + `mask_pii()` audit log (`src/analyzer.py`).
* **Prompt Utama (`PROMPT_VERSION = "v1.2.0"`):** Dikelola terpusat di `src/prompts.py` dengan delimiter `<PESAN_UNTUK_DIPERIKSA>`, instruksi netralitas bahasa daerah, 3 contoh Few-Shot selang-seling, dan 3 langkah CoT.
* **Penanganan Kegagalan:** (1) *Retry* ke daftar `FALLBACK_GROQ_MODELS` bila model utama gagal; (2) `_heuristic_fallback()` lokal bila API tidak tersedia/rate-limit; (3) Guardrail anti-injection mencegah pesan terindikasi injeksi dilabeli `Aman`.

---

## 6. Evaluasi
* **Set Uji:** 30 sampel sintetis berimbang (`10 Penipuan`, `10 Mencurigakan`, `10 Aman`) di `data/eval_dataset.json` (`eval/testset.csv`), mencakup *prompt injection* (`T09`) serta bahasa Sunda (`T23`) dan Jawa (`T30`).
* **Hasil Pengukuran Aktual (`evaluate.py --ab`):**

| Mode | Accuracy | Macro F1 | Penipuan F1 | Mencurigakan F1 | Aman F1 | Avg Latensi | Total Tokens |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: `zeroshot` (Baseline)** | 86,67% | 86,11% | 0,8333 | 0,7500 | 1,0000 | 4.490,8 ms | 41.270 |
| **B: `full` (Pipeline Lengkap)** | **90,00%** | **89,77%** | **0,8696** | **0,8235** | **1,0000** | 10.687,0 ms | 79.100 |

* **Analisis Kesalahan:**
  1. Seluruh 10 sampel `Aman` (termasuk bahasa Sunda & Jawa) mendapat **Precision & Recall 100%**.
  2. Seluruh 10 sampel `Penipuan` berhasil terdeteksi (**Recall 100%**).
  3. Tiga kesalahan pada mode `full` (10%) terjadi pada kelas `Mencurigakan` (Recall `70%`) yang diklasifikasikan lebih ketat sebagai `Penipuan` (Precision `Penipuan` `76,92%`). Model cenderung konservatif pada pesan berisiko ambigu.

---

## 7. Keamanan, Etika, dan Biaya
* **Keamanan (Modul 11):** Pemisahan data via `<PESAN_UNTUK_DIPERIKSA>`, batas 2.000 karakter, deteksi pola *prompt injection*, validasi kategori keluaran, alat *read-only* lokal, dan API key aman di `.env` (`docs/security-checklist.md`).
* **Etika & Audit Bias (Modul 12):** Audit pada kelas `Aman` (formal vs informal/Sunda/Jawa) menunjukkan **0 false positive**. UI menampilkan penalaran CoT, sitasi RAG, dan *disclaimer* verifikasi manual, serta `mask_pii()` menyamarkan PII pada log (`docs/bias-audit.md`).
* **Biaya & Keandalan (Modul 13):** Berdasarkan 79.100 token untuk 30 sampel mode `full` (~2.637 token/pesan), biaya rata-rata adalah **~\$0,00166/pesan**. Proyeksi **1.000 pengguna** (5 pesan/bulan = 5.000 pesan) sebesar **~\$8,32/bulan** tanpa cache, atau **~\$6,64/bulan** dengan asumsi 20% *cache hit* (`docs/cost-estimate.md`).

---

## 8. Keterbatasan
1. **Ukuran Set Uji Terbatas:** Evaluasi baru dilakukan pada 30 sampel sintetis; angka 90,00% belum dapat digeneralisasi secara statistik ke seluruh variasi pesan penipuan di lapangan.
2. **Trade-off Latensi & Token:** Mode `full` membutuhkan rata-rata ~10,69 detik/pesan dan ~2.637 token (2,38× lebih lambat dari `zeroshot`) akibat prompt lebih panjang dan *rate-limit* API gratis.
3. **Cakupan Teks Saja:** Sistem belum dapat membaca tangkapan layar (*screenshot*) percakapan atau pesan suara karena modul Multimodal sengaja belum diaktifkan.
4. **Keterbatasan Fallback Lokal:** Jika API Groq mati total, `_heuristic_fallback()` hanya mengandalkan aturan regex kata kunci dan tidak memahami konteks kalimat kompleks.

---

## 9. Rencana Kelanjutan
1. Memperluas dataset uji menjadi 200+ sampel lintas daerah dan modus terbaru untuk validasi statistik yang lebih kuat.
2. Mengoptimalkan panjang prompt dan *caching* semantik agar rata-rata latensi turun di bawah 3 detik (`R6`).
3. Menambahkan modul OCR/Multimodal (Modul 9) sebagai opsi untuk memindai tangkapan layar bukti transfer atau chat penipuan.
4. Menambahkan tombol umpan balik pengguna (*false positive / false negative report*) yang teranonimisasi untuk pembaruan berkala `knowledge_base.json`.
