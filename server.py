from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import certifi

# Fix SSL Windows
os.environ["SSL_CERT_FILE"] = certifi.where()

app = Flask(__name__)
CORS(app)

OPENROUTER_API_KEY = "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"

@app.route("/rewrite", methods=["POST"])
def rewrite_text():
    data = request.json
    text = data.get("text", "")
    style = data.get("style", "professional")

    if not text:
        return jsonify({"error": "No text provided"}), 400

    if len(text.split()) > 150:
        return jsonify({"error": "Text too long (max 150 words for free version)"}), 400

    prompt = f"""
Rewrite the following text in a {style} tone.
Keep the original meaning but improve clarity and fluency.

Text:
{text}
"""

    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",  # Required by OpenRouter
                "X-Title": "AI Text Rewriter"
            },
            json={
                "model": "openai/gpt-oss-20b:free",
                "messages": [
                    {"role": "system", "content": "You are a helpful writing assistant."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7
            },
            timeout=60
        )

        result = response.json()

        if "error" in result:
            return jsonify({"error": result["error"]["message"]}), 500

        rewritten_text = result["choices"][0]["message"]["content"]

        return jsonify({"result": rewritten_text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

