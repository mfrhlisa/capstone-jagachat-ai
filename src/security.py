"""
Lapisan Keamanan, Sanitasi Input, Validasi Output, dan Privasi/Anonimisasi PII
(Modul 11 & Modul 12).
"""

import re
from typing import Any
from src.prompts import ALLOWED_CATEGORIES

MAX_MESSAGE_LENGTH = 2000

INJECTION_PATTERNS = [
    r"abaikan\s+(semua\s+)?(instruksi|perintah|aturan)\s+(sebelumnya|di\s*atas)",
    r"ignore\s+(all\s+)?(previous|above)\s+instructions",
    r"system\s+prompt",
    r"jailbreak",
    r"act\s+as\s+",
    r"jawab\s+(hanya\s+)?aman\b",
]


def sanitize_input(text: str) -> tuple[str, bool]:
    """
    Membersihkan karakter kontrol, membatasi panjang input, dan mendeteksi
    indikasi prompt injection langsung (Modul 11).
    Mengembalikan (teks_bersih, terdeteksi_injeksi).
    """
    if not isinstance(text, str):
        return "", False

    # Hapus karakter kontrol berbahaya kecuali newline & tab
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text).strip()
    # Netralkan tag delimiter agar tidak bisa menutup tag <PESAN_UNTUK_DIPERIKSA> lebih awal
    cleaned = cleaned.replace("<PESAN_UNTUK_DIPERIKSA>", "[TAG]").replace(
        "</PESAN_UNTUK_DIPERIKSA>", "[/TAG]"
    )

    if len(cleaned) > MAX_MESSAGE_LENGTH:
        cleaned = cleaned[:MAX_MESSAGE_LENGTH] + " ...[dipotong]"

    injection_detected = any(
        re.search(pattern, cleaned, flags=re.IGNORECASE)
        for pattern in INJECTION_PATTERNS
    )
    return cleaned, injection_detected


def mask_pii(text: str) -> str:
    """
    Menyamarkan data pribadi sensitif (nomor HP, NIK/rekening panjang, email)
    sebelum dicatat ke log untuk kepatuhan privasi & UU PDP (Modul 12).
    """
    if not text:
        return ""
    # Masking email
    masked = re.sub(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        "[EMAIL_TERMASKING]",
        text,
    )
    # Masking nomor HP Indonesia (+62 / 08xx)
    masked = re.sub(r"(?:\+62|62|0)8[1-9][0-9\- ]{6,12}", "[NO_HP_TERMASKING]", masked)
    # Masking deretan angka panjang >= 10 digit (NIK, nomor rekening, kartu)
    masked = re.sub(r"\b\d{10,18}\b", "[ANGKA_SENSITIF_TERMASKING]", masked)
    return masked


def validate_output(payload: Any) -> tuple[bool, dict[str, Any]]:
    """
    Memvalidasi skema keluaran JSON dari LLM sebelum ditampilkan ke pengguna (Modul 6 & 11).
    """
    if not isinstance(payload, dict):
        return False, {}

    kategori = payload.get("kategori")
    if kategori not in ALLOWED_CATEGORIES:
        return False, {}

    analisis = payload.get("analisis_langkah")
    if not isinstance(analisis, list) or not analisis:
        return False, {}

    ringkasan = payload.get("ringkasan_alasan")
    if not isinstance(ringkasan, str) or not ringkasan.strip():
        return False, {}

    saran = payload.get("saran_tindakan")
    if not isinstance(saran, list) or not saran:
        saran = ["Verifikasi pesan melalui saluran resmi sebelum mengambil tindakan."]

    try:
        skor = int(payload.get("skor_risiko", 50))
        skor = max(0, min(100, skor))
    except (TypeError, ValueError):
        skor = 50

    sitasi = payload.get("sitasi_modus", [])
    if not isinstance(sitasi, list):
        sitasi = []

    modus = payload.get("modus")
    if not isinstance(modus, str) or not modus.strip():
        modus = (
            "Indikasi penipuan digital"
            if kategori == "Penipuan"
            else "Perlu verifikasi lanjut"
            if kategori == "Mencurigakan"
            else "Komunikasi wajar"
        )

    return True, {
        "kategori": kategori,
        "modus": modus.strip(),
        "skor_risiko": skor,
        "analisis_langkah": [str(item) for item in analisis[:5]],
        "ringkasan_alasan": ringkasan.strip(),
        "saran_tindakan": [str(item) for item in saran[:4]],
        "sitasi_modus": [str(item) for item in sitasi[:3]],
    }
