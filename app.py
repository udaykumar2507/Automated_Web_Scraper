from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
from scraper import SmartScraper
from rag_store import RAGStore
from groq import Groq

load_dotenv()

# Serve React build from frontend/build
app = Flask(__name__, static_folder="frontend/build", static_url_path="")
CORS(app)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
rag = RAGStore()


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/scrape", methods=["POST"])
def scrape():
    data = request.get_json()
    url       = data.get("url", "").strip()
    fields    = data.get("fields", [])
    max_pages = int(data.get("max_pages", 3))
    delay     = float(data.get("delay", 1.0))
    mode      = data.get("mode", "ai")
    save_rag  = data.get("save_rag", True)

    if not url:
        return jsonify({"error": "URL is required"}), 400
    if not fields:
        return jsonify({"error": "At least one field is required"}), 400
    if not GROQ_API_KEY and mode == "ai":
        return jsonify({"error": "API key not configured on server"}), 500

    try:
        scraper = SmartScraper(
            api_key=GROQ_API_KEY if mode == "ai" else None,
            fields=fields,
            delay=delay
        )

        all_results = []
        pages_scraped = 0

        for page_num in range(1, max_pages + 1):
            page_url = scraper.get_page_url(url, page_num)
            html = scraper.fetch_page(page_url)
            if html is None:
                break
            results = scraper.extract_fields(html, page_url, page_num)
            if not results:
                break
            all_results.extend(results)
            pages_scraped = page_num

        stored_count = 0
        if save_rag and all_results:
            stored_count = rag.store(all_results, url, fields)

        return jsonify({
            "success": True,
            "records": all_results,
            "total": len(all_results),
            "pages_scraped": pages_scraped,
            "fields": fields,
            "stored_in_rag": stored_count
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "Question is required"}), 400
    if not GROQ_API_KEY:
        return jsonify({"error": "API key not configured"}), 500

    stats = rag.get_stats()
    if stats["total_records"] == 0:
        return jsonify({"error": "No scraped data stored yet. Scrape something first."}), 400

    hits = rag.query(question, n_results=15)
    if not hits:
        return jsonify({"answer": "No relevant data found for your question.", "context": []})

    context = "\n".join([f"- {h['text']}" for h in hits])

    prompt = f"""You are a data analyst. The user scraped website data shown below.
Answer the question accurately using ONLY the data provided.

Important rules:
- If the question asks for cheapest, lowest, minimum — compare the actual numeric values and return the correct one.
- If the question asks for most expensive, highest, maximum — do the same.
- Always mention the specific item name and its value in your answer.
- If you cannot determine the answer from the data, say so clearly.

Scraped data:
{context}

Question: {question}

Give a short, direct answer."""

    client = Groq(api_key=GROQ_API_KEY)
    message = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )

    answer = message.choices[0].message.content.strip()

    return jsonify({
        "answer": answer,
        "context_used": len(hits),
        "sources": list(set(h["source"] for h in hits))
    })


@app.route("/rag/stats", methods=["GET"])
def rag_stats():
    return jsonify(rag.get_stats())


@app.route("/rag/clear", methods=["POST"])
def rag_clear():
    rag.clear()
    return jsonify({"success": True, "message": "RAG store cleared."})


# Catch-all so React Router works
@app.errorhandler(404)
def not_found(e):
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
