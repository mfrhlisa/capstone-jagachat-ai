"""
Function Calling / Tool Use dengan JSON Schema (Modul 8).
Menerapkan prinsip least privilege (hanya fungsi inspeksi read-only lokal)
dan validasi argumen sebelum eksekusi.
"""

import re
from typing import Any

SHORTLINK_DOMAINS = ("bit.ly", "tinyurl.com", "s.id", "t.co", "cutt.ly", "rb.gy")
SUSPICIOUS_TLDS = (".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".gq", ".click")
DANGEROUS_EXTENSIONS = (".apk", ".exe", ".bat", ".scr", ".vbs")

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "inspect_urls_and_attachments",
            "description": (
                "Memeriksa keberadaan URL, shortlink, domain mencurigakan, atau "
                "lampiran berbahaya (.apk/.exe) di dalam teks pesan."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Teks pesan dari orang asing yang akan diperiksa.",
                    }
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_sensitive_requests",
            "description": (
                "Mendeteksi pola permintaan data rahasia (OTP, PIN, CVV, KTP) atau "
                "permintaan transfer uang/deposit dan urgensi palsu."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Teks pesan dari orang asing yang akan diperiksa.",
                    }
                },
                "required": ["text"],
            },
        },
    },
]


def inspect_urls_and_attachments(text: str) -> dict[str, Any]:
    """Memeriksa tautan, shortlink, TLD berisiko, dan lampiran berbahaya."""
    lower = text.lower()
    urls = re.findall(r"(?:https?://|www\.)[^\s]+", lower)
    # Tangkap juga domain tanpa skema seperti bit.ly/xxx atau bca-info.xyz
    bare_domains = re.findall(
        r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|id|xyz|top|tk|ly|click)\b(?:/[^\s]*)?",
        lower,
    )
    all_links = list(dict.fromkeys(urls + bare_domains))

    found_shortlinks = [d for d in SHORTLINK_DOMAINS if d in lower]
    found_tlds = [tld for tld in SUSPICIOUS_TLDS if tld in lower]
    found_extensions = re.findall(r"[\w\-.]+\.(?:apk|exe|bat|scr|vbs)\b", lower)

    risk_flags = []
    if found_extensions:
        risk_flags.append(f"Lampiran berbahaya terdeteksi: {', '.join(found_extensions)}")
    if found_shortlinks:
        risk_flags.append(f"Shortlink terdeteksi: {', '.join(found_shortlinks)}")
    if found_tlds:
        risk_flags.append(f"Domain TLD berisiko: {', '.join(found_tlds)}")

    return {
        "links_found": all_links,
        "dangerous_attachments": found_extensions,
        "shortlinks": found_shortlinks,
        "suspicious_tlds": found_tlds,
        "risk_flags": risk_flags,
    }


def detect_sensitive_requests(text: str) -> dict[str, Any]:
    """Mendeteksi permintaan OTP/PIN/CVV/KTP, transfer dana, atau urgensi manipulatif."""
    lower = text.lower()
    patterns = {
        "permintaan_otp_pin": r"\b(otp|pin|cvv|password|kata sandi|kode verifikasi|6 digit)\b",
        "permintaan_identitas": r"\b(foto ktp|nik|kk|kartu keluarga|tanggal lahir)\b",
        "permintaan_uang": r"\b(transfer|kirim uang|pinjam|deposit|biaya admin|pajak pemenang|jaminan)\b",
        "urgensi_palsu": r"\b(segera|urgent|10 menit|24 jam|diblokir|terblokir|denda|ditahan)\b",
        "iming_iming": r"\b(menang undian|mendapatkan\s+\d+|hadiah|profit pasti|komisi|bansos|langsung cair|miliar|milliar|cash|tunai)\b",
    }

    matched = [
        label for label, pat in patterns.items() if re.search(pat, lower)
    ]
    return {
        "sensitive_indicators": matched,
        "indicator_count": len(matched),
    }


def execute_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Eksekutor tool dengan validasi argumen (Modul 8)."""
    if not isinstance(arguments, dict) or not isinstance(arguments.get("text"), str):
        return {"error": "Argumen 'text' wajib berupa string."}

    text = arguments["text"]
    if name == "inspect_urls_and_attachments":
        return inspect_urls_and_attachments(text)
    if name == "detect_sensitive_requests":
        return detect_sensitive_requests(text)
    return {"error": f"Tool '{name}' tidak dikenal."}
