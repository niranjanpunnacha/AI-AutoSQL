from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from pymongo import MongoClient
import json
from datetime import datetime

# 🔑 Gemini API Key
genai.configure(api_key="AIzaSyC1Nx1QeTF9hqGlR_HDYKvrO2AnDRN2-oA")

model = genai.GenerativeModel("gemini-3-flash-preview")

app = Flask(__name__)

# 🔗 MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["ai_chat_db"]
collection = db["user_data"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_text = request.json["message"]

    prompt = f"""
    You are an information extraction system.

    Extract ALL possible user-related information
    from the text below and return ONLY valid JSON.

    Rules:
    - Use meaningful keys (name, dob, age, phone, email, city, hobby, etc.)
    - Convert dates to YYYY-MM-DD format if possible
    - Numbers must be numbers
    - Ignore unknown info
    - No explanations

    Text:
    "{user_text}"
    """

    try:
        ai_response = model.generate_content(prompt).text
        ai_response = ai_response.replace("```json", "").replace("```", "").strip()
        data = json.loads(ai_response)

        data["_original_text"] = user_text
        data["_created_at"] = datetime.utcnow()

        collection.insert_one(data)

        reply = "✅ Stored successfully:\n" + json.dumps(data, indent=2)

    except Exception as e:
        reply = "❌ Could not understand the data properly."

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)
