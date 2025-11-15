from flask import Flask, render_template, request, jsonify
import requests
import json

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------
# NEW FIXED ENDPOINT: /ask
# --------------------------
@app.route("/ask", methods=["POST"])
def ask_ai():
    user_message = request.json.get("message", "")

    payload = {
        "model": "llama2",  # YOU HAVE THIS INSTALLED
        "prompt": f"You are an appointment booking AI assistant. Continue the conversation. User said: {user_message}"
    }

    response = requests.post(
        "http://localhost:11434/api/generate",
        json=payload,  # <— better than data=json.dumps()
        headers={"Content-Type": "application/json"}
    )

    # Handle Ollama streaming format
    try:
        lines = response.text.split("\n")
        full_reply = ""

        for line in lines:
            if not line.strip():
                continue
            try:
                json_line = json.loads(line)
                full_reply += json_line.get("response", "")
            except:
                pass
    except:
        full_reply = "Error parsing Ollama response."

    return jsonify({"reply": full_reply})


# OLD ENDPOINT (still available)
@app.route("/ai", methods=["POST"])
def ai_voice():
    user_text = request.json["text"]

    payload = {
        "model": "llama2",
        "prompt": f"You are an appointment booking AI. Collect name, date, time, and phone. User said: {user_text}"
    }

    r = requests.post(
        "http://localhost:11434/api/generate",
        json=payload,
        headers={"Content-Type": "application/json"}
    )

    data = r.json()
    reply = data.get("response", "Sorry, I couldn’t generate a reply.")
    return {"reply": reply}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)

