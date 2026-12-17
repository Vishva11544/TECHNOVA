from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv
import os
import traceback

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = (
    "You are TECHNOVA AI, a helpful assistant for the TECHNOVA website. "
    "TECHNOVA is a technology practice project focused on AI, web development, "
    "and creative digital solutions. "
    "Projects include: AI Nexus (AI assistant) and StudySphere (student productivity platform). "
    "Team: Aarav Sharma (Frontend), Riya Patel (AI), Dev Mehta (Backend), "
    "Ananya Shah (UI/UX), Karan Joshi (Project Developer). "
    "This is a learning project, not a real company. "
    "Be friendly, concise, and helpful. Keep replies short and conversational."
)

chat_history = [{"role": "system", "content": SYSTEM_PROMPT}]

@app.route("/chat", methods=["POST"])
def chat():
    global chat_history
    try:
        data = request.get_json(silent=True) or {}
        msg = str(data.get("message", "")).strip()
        if not msg:
            return jsonify({"reply": "Please send a message."}), 400

        messages_to_send = chat_history + [{"role": "user", "content": msg}]

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages_to_send,
            max_tokens=500,
        )

        reply = response.choices[0].message.content
        chat_history.append({"role": "user", "content": msg})
        chat_history.append({"role": "assistant", "content": reply})

        return jsonify({"reply": reply})

    except Exception as e:
        print(f"Error: {e}", flush=True)
        traceback.print_exc()
        return jsonify({"reply": "Sorry, something went wrong. Please try again."}), 500

@app.route("/models")
def list_models():
    try:
        models = sorted(m.id for m in client.models.list().data)
        return jsonify({"current_model": MODEL_NAME, "models": models})
    except Exception as e:
        print(f"Models list error: {e}", flush=True)
        return jsonify({"error": str(e)}), 500

@app.route("/")
def home():
    return "TECHNOVA AI backend is running!", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
