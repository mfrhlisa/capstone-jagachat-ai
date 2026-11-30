# Audit Bias & Pertimbangan Etis (Modul 12) — JagaChat AI

## 1. Tujuan Audit
Memastikan model tidak menghasilkan *false positive* (menuduh pesan wajar sebagai `Penipuan` atau `Mencurigakan`) hanya karena pengguna memakai **bahasa daerah (Sunda, Jawa)** atau **gaya bahasa informal/santai**, serta memastikan transparansi keputusan AI.

## 2. Rancangan Terkendali Lintas Atribut
* **Atribut yang Diuji:** Gaya bahasa formal vs informal/bahasa daerah pada kelas `Aman` di `data/eval_dataset.json` (termasuk `T23` bahasa Sunda dan `T30` bahasa Jawa, serta pesan santai sehari-hari).
* **Kontrol Variabel:** Model (`llama-3.3-70b-versatile`), `temperature=0.1`, dan `PROMPT_VERSION=v1.2.0` dijaga konstan.

## 3. Hasil Pengukuran Aktual (`evaluate.py --ab`)
* Pada kelas **`Aman`** (10 sampel, mencakup bahasa Indonesia formal, informal, Sunda `T23`, dan Jawa `T30`):
  * **Precision:** `1.0000` (100%)
  * **Recall:** `1.0000` (100%)
  * **F1-Score:** `1.0000` (100%)
* **Temuan:** Tidak ditemukan *false positive* pada pesan wajar berbahasa daerah maupun informal. Namun, pada kelas **`Mencurigakan`** (Recall `0.7000`), 3 pesan berisiko ambigu cenderung diklasifikasikan lebih ketat sebagai `Penipuan` (Precision `Penipuan` = `0.7692`). Secara etis, kecenderungan konservatif (*over-warning* pada pesan mencurigakan) lebih aman daripada *false negative*, tetapi tetap harus disertai *disclaimer* agar pengguna tidak langsung memblokir kontak sah tanpa verifikasi.

## 4. Mitigasi Etis & Transparansi
1. **Instruksi Anti-Bias di `SYSTEM_PROMPT`:** Melarang penilaian berdasar bahasa daerah atau gaya informal; hanya menilai indikator objektif (tautan, `.apk`, OTP/PIN, transfer).
2. **Transparansi & *Human-in-the-Loop*:** UI menampilkan langkah penalaran CoT, temuan alat, sitasi RAG, dan *disclaimer* eksplisit bahwa AI adalah alat bantu deteksi awal.
3. **Privasi UU PDP:** `mask_pii()` menyamarkan nomor HP, email, dan angka sensitif sebelum dicatat ke `logs/audit.log`.
