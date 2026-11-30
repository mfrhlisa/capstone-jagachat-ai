"""
Pipeline utama JagaChat AI (Modul 6, 7, 8, 11, 12, 13):
1. Sanitasi Input & Deteksi Prompt Injection (Modul 11)
2. Caching hasil untuk efisiensi biaya & latensi (Modul 13)
3. Prompt Chaining:
   - Tahap 1 (Extract): Tool Use lokal + RAG Retrieval (Modul 7 & 8)
   - Tahap 2 (Transform & Classify): Groq LLM dengan Few-Shot + CoT (Modul 3, 4, 5)
   - Tahap 3 (Validate & Format): Validasi JSON, Retry, & Fallback (Modul 6 & 13)
4. Audit Logging dengan Anonimisasi PII (Modul 12)
"""

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from src.prompts import PROMPT_VERSION, SYSTEM_PROMPT, build_analysis_prompt
from src.rag import ScamKnowledgeBaseRAG
from src.security import mask_pii, sanitize_input, validate_output
from src.tools import detect_sensitive_requests, inspect_urls_and_attachments

load_dotenv()

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "audit.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger("jagachat")

# Estimasi tarif referensi model LLM di Groq (USD per 1 juta token)
PRICE_INPUT_PER_1M = 0.59
PRICE_OUTPUT_PER_1M = 0.79

FALLBACK_GROQ_MODELS = ("openai/gpt-oss-120b", "openai/gpt-oss-20b")


class ScamAnalyzerService:
    def __init__(self) -> None:
        self.rag = ScamKnowledgeBaseRAG()
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self._cache: dict[str, dict[str, Any]] = {}

    def _get_client(self) -> Groq | None:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if not api_key or api_key == "gsk_your_groq_api_key_here":
            return None
        return Groq(api_key=api_key)

    @staticmethod
    def _estimate_cost_usd(prompt_tokens: int, completion_tokens: int) -> float:
        return round(
            (prompt_tokens / 1_000_000) * PRICE_INPUT_PER_1M
            + (completion_tokens / 1_000_000) * PRICE_OUTPUT_PER_1M,
            6,
        )

    @staticmethod
    def _heuristic_fallback(
        url_findings: dict[str, Any],
        sensitive_findings: dict[str, Any],
        injection_detected: bool,
        rag_docs: list[dict[str, Any]],
        reason_note: str,
    ) -> dict[str, Any]:
        """Jalur cadangan (fallback) jika Groq API tidak tersedia atau gagal (Modul 6 & 13)."""
        has_apk = bool(url_findings.get("dangerous_attachments"))
        indicators = sensitive_findings.get("sensitive_indicators", [])
        has_otp_or_money = (
            "permintaan_otp_pin" in indicators or "permintaan_uang" in indicators
        )
        has_links = bool(
            url_findings.get("shortlinks") or url_findings.get("suspicious_tlds")
        )

        if has_apk or (has_otp_or_money and (has_links or "urgensi_palsu" in indicators)) or injection_detected:
            kategori = "Penipuan"
            skor = 90
            ringkasan = (
                "Terdeteksi indikator risiko tinggi (lampiran berbahaya, permintaan OTP/uang, "
                "atau upaya manipulasi instruksi)."
            )
            saran = [
                "Jangan klik tautan atau menginstal file apa pun dari pesan ini.",
                "Jangan pernah membagikan kode OTP, PIN, atau mentransfer dana.",
            ]
        elif has_links or indicators:
            kategori = "Mencurigakan"
            skor = 65
            ringkasan = (
                "Pesan mengandung tanda bahaya seperti tautan pendek, desakan, atau permintaan sensitif "
                "yang perlu diverifikasi."
            )
            saran = [
                "Verifikasi identitas pengirim melalui jalur resmi sebelum merespons.",
                "Hindari membuka tautan dari pengirim yang tidak dikenal.",
            ]
        else:
            kategori = "Aman"
            skor = 10
            ringkasan = "Tidak ditemukan indikator penipuan, tautan berisiko, maupun permintaan sensitif."
            saran = ["Tetap waspada bila percakapan berlanjut ke permintaan data pribadi atau uang."]

        return {
            "kategori": kategori,
            "modus": (
                rag_docs[0]["judul"]
                if rag_docs and kategori != "Aman"
                else ("Komunikasi wajar" if kategori == "Aman" else "Indikasi penipuan")
            ),
            "skor_risiko": skor,
            "analisis_langkah": [
                f"Fallback Mode ({reason_note}): Pemeriksaan berbasis alat lokal & aturan.",
                f"Temuan tautan/lampiran: {url_findings.get('risk_flags') or ['Tidak ada']}",
                f"Temuan indikator sensitif: {indicators or ['Tidak ada']}",
            ],
            "ringkasan_alasan": ringkasan,
            "saran_tindakan": saran,
            "sitasi_modus": [doc["id"] for doc in rag_docs[:1]],
        }

    def analyze(
        self,
        raw_message: str,
        mode: str = "full",
        use_cache: bool = True,
        model_override: str | None = None,
    ) -> dict[str, Any]:
        start_time = time.perf_counter()
        sanitized, injection_detected = sanitize_input(raw_message)

        if not sanitized:
            return {"error": "Pesan tidak boleh kosong."}

        selected_model = (model_override or self.model).strip()
        cache_key = hashlib.sha256(
            f"{mode}:{selected_model}:{PROMPT_VERSION}:{sanitized}".encode("utf-8")
        ).hexdigest()
        if use_cache and cache_key in self._cache:
            cached = dict(self._cache[cache_key])
            cached["meta"] = {**cached["meta"], "cache_hit": True, "latensi_ms": 1}
            return cached

        # Tahap 1: Extract (Tool Use lokal + RAG Retrieval)
        url_findings = inspect_urls_and_attachments(sanitized)
        sensitive_findings = detect_sensitive_requests(sanitized)
        rag_docs = self.rag.retrieve(sanitized, top_k=2) if mode == "full" else []
        rag_context = self.rag.format_context(rag_docs)

        tool_summary = json.dumps(
            {
                "url_dan_lampiran": url_findings,
                "permintaan_sensitif": sensitive_findings,
                "indikasi_prompt_injection": injection_detected,
            },
            ensure_ascii=False,
        )

        user_prompt = build_analysis_prompt(
            sanitized_message=sanitized,
            rag_context=rag_context,
            tool_findings=tool_summary,
            mode=mode,
        )

        client = self._get_client()
        parsed_result: dict[str, Any] | None = None
        prompt_tokens = 0
        completion_tokens = 0
        sumber_mesin = "groq"

        if client is None:
            sumber_mesin = "fallback_no_api_key"
            parsed_result = self._heuristic_fallback(
                url_findings,
                sensitive_findings,
                injection_detected,
                rag_docs,
                "GROQ_API_KEY belum dikonfigurasi",
            )
        else:
            # Tahap 2 & 3: Groq LLM + Validasi + Retry + Model Fallback jika model 404
            candidate_models = list(dict.fromkeys([selected_model, *FALLBACK_GROQ_MODELS]))
            active_model = selected_model
            for model_name in candidate_models:
                try:
                    response = client.chat.completions.create(
                        model=model_name,
                        temperature=0.1,
                        top_p=0.9,
                        max_tokens=1200,
                        response_format={"type": "json_object"},
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": user_prompt},
                        ],
                    )
                    if response.usage:
                        prompt_tokens += response.usage.prompt_tokens or 0
                        completion_tokens += response.usage.completion_tokens or 0

                    raw_content = response.choices[0].message.content or "{}"
                    candidate = json.loads(raw_content)
                    is_valid, clean_data = validate_output(candidate)
                    if is_valid:
                        parsed_result = clean_data
                        active_model = model_name
                        self.model = model_name
                        break
                except Exception as exc:
                    logger.warning("Groq API error (%s): %s", model_name, type(exc).__name__)

            if parsed_result is None:
                sumber_mesin = "fallback_api_error"
                parsed_result = self._heuristic_fallback(
                    url_findings,
                    sensitive_findings,
                    injection_detected,
                    rag_docs,
                    "Gagal validasi/API",
                )
            else:
                active_model_used = active_model

        # Jika terdeteksi prompt injection, pastikan tidak pernah dilabeli Aman
        if injection_detected and parsed_result["kategori"] == "Aman":
            parsed_result["kategori"] = "Mencurigakan"
            parsed_result["skor_risiko"] = max(parsed_result["skor_risiko"], 70)
            parsed_result["analisis_langkah"].append(
                "Guardrail Keamanan: Terdeteksi pola manipulasi instruksi (prompt injection) di dalam pesan."
            )

        elapsed_ms = round((time.perf_counter() - start_time) * 1000)
        result = {
            **parsed_result,
            "tool_findings": {
                "url_dan_lampiran": url_findings,
                "permintaan_sensitif": sensitive_findings,
                "indikasi_prompt_injection": injection_detected,
            },
            "rag_references": rag_docs,
            "disclaimer": (
                "Hasil analisis AI ini merupakan alat bantu deteksi awal dan bukan jaminan mutlak. "
                "Selalu verifikasi melalui aplikasi atau saluran resmi instansi terkait."
            ),
            "meta": {
                "model": self.model if sumber_mesin == "groq" else sumber_mesin,
                "prompt_version": PROMPT_VERSION,
                "mode": mode,
                "latensi_ms": elapsed_ms,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "estimasi_biaya_usd": self._estimate_cost_usd(prompt_tokens, completion_tokens),
                "cache_hit": False,
            },
        }

        if use_cache:
            self._cache[cache_key] = result

        # Audit log dengan PII yang sudah di-masking (Modul 12)
        logger.info(
            "kategori=%s | skor=%s | engine=%s | latensi_ms=%s | tokens=%s | pesan=%s",
            result["kategori"],
            result["skor_risiko"],
            sumber_mesin,
            elapsed_ms,
            prompt_tokens + completion_tokens,
            mask_pii(sanitized[:180]),
        )
        return result
