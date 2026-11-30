"""
Skrip Evaluasi Sistematis & Eksperimen A/B Prompt (Modul 10).
Menghitung Accuracy, Precision, Recall, F1-Score, Latensi, dan Konsumsi Token
pada 30 data uji berlabel (Penipuan, Mencurigakan, Aman).
"""

import argparse
import json
from pathlib import Path
from sklearn.metrics import accuracy_score, classification_report

from src.analyzer import ScamAnalyzerService
from src.prompts import ALLOWED_CATEGORIES

DATASET_PATH = Path(__file__).resolve().parent / "data" / "eval_dataset.json"


def run_eval(mode: str = "full", limit: int | None = None) -> dict:
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    if limit:
        dataset = dataset[:limit]

    service = ScamAnalyzerService()
    y_true = []
    y_pred = []
    total_latency = 0
    total_tokens = 0
    total_cost = 0.0

    for item in dataset:
        res = service.analyze(item["text"], mode=mode, use_cache=False)
        y_true.append(item["label"])
        y_pred.append(res["kategori"])
        total_latency += res["meta"]["latensi_ms"]
        total_tokens += res["meta"]["prompt_tokens"] + res["meta"]["completion_tokens"]
        total_cost += res["meta"]["estimasi_biaya_usd"]

    acc = accuracy_score(y_true, y_pred)
    report = classification_report(
        y_true,
        y_pred,
        labels=list(ALLOWED_CATEGORIES),
        output_dict=True,
        zero_division=0,
    )

    summary = {
        "mode": mode,
        "jumlah_sampel": len(dataset),
        "accuracy": round(acc, 4),
        "macro_f1": round(report["macro avg"]["f1-score"], 4),
        "avg_latensi_ms": round(total_latency / len(dataset), 2),
        "total_tokens": total_tokens,
        "estimasi_biaya_usd": round(total_cost, 6),
        "per_kelas": {
            label: {
                "precision": round(report[label]["precision"], 4),
                "recall": round(report[label]["recall"], 4),
                "f1": round(report[label]["f1-score"], 4),
            }
            for label in ALLOWED_CATEGORIES
        },
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluasi JagaChat AI (Modul 10)")
    parser.add_argument("--ab", action="store_true", help="Jalankan A/B test: zeroshot vs full")
    parser.add_argument("--limit", type=int, default=None, help="Batasi jumlah sampel uji")
    args = parser.parse_args()

    if args.ab:
        res_a = run_eval(mode="zeroshot", limit=args.limit)
        res_b = run_eval(mode="full", limit=args.limit)
        output = {"A_zeroshot": res_a, "B_full_pipeline": res_b}
    else:
        output = run_eval(mode="full", limit=args.limit)

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
