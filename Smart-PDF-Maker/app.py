import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv
from utils.ai_generator import generate_information
from utils.pdf_generator import create_pdf

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
PDF_DIR = os.path.join(app.root_path, "generated_pdfs")
os.makedirs(PDF_DIR, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/api/generate")
def generate():
    data = request.get_json(silent=True) or {}
    topic = (data.get("topic") or "").strip()
    language = data.get("language", "Hindi + English")
    detail = data.get("detail", "detailed")
    if not topic:
        return jsonify({"error": "Please enter a topic."}), 400
    if len(topic) > 180:
        return jsonify({"error": "Topic must be 180 characters or fewer."}), 400
    try:
        content = generate_information(topic, language, detail)
        return jsonify({"content": content})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

@app.post("/api/pdf")
def make_pdf():
    data = request.get_json(silent=True) or {}
    topic = (data.get("topic") or "").strip()
    content = (data.get("content") or "").strip()
    language = data.get("language", "Hindi + English")
    if not topic or not content:
        return jsonify({"error": "Topic and content are required."}), 400
    try:
        filename = create_pdf(topic, content, language, PDF_DIR)
        return jsonify({"download_url": f"/download/{filename}", "filename": filename})
    except Exception as exc:
        return jsonify({"error": f"PDF could not be created: {exc}"}), 500

@app.get("/download/<path:filename>")
def download(filename):
    return send_from_directory(PDF_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG") == "1")
