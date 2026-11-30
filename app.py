"""
Aplikasi Web Chatbot JagaChat AI (Flask + CSS + Groq API).
Menjalankan antarmuka chatbot untuk mengecek pesan dari orang asing ke dalam 3 kriteria:
1. Penipuan
2. Mencurigakan
3. Aman
"""

import os
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from src.analyzer import ScamAnalyzerService

load_dotenv()

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
analyzer = ScamAnalyzerService()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    api_configured = bool(
        os.getenv("GROQ_API_KEY", "").strip()
        and os.getenv("GROQ_API_KEY", "").strip() != "gsk_your_groq_api_key_here"
    )
    return jsonify(
        {
            "status": "ok",
            "groq_api_configured": api_configured,
            "model": analyzer.model,
        }
    )


@app.route("/api/analyze", methods=["POST"])
def analyze_message():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    model_override = data.get("model")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Silakan masukkan isi pesan yang ingin diperiksa."}), 400

    result = analyzer.analyze(message, mode="full", model_override=model_override)
    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=port, debug=debug)
