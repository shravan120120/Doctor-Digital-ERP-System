from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
import os
import google.generativeai as genai

chatbot_bp = Blueprint("chatbot", __name__)

@chatbot_bp.route("/", methods=["POST"])
# @jwt_required() # User might want it to be public or private, let's keep it public for now or same as others. Let's not require JWT so anyone can ask on the site.
def chat():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    user_message = data["message"]
    
    # Check if API key is in environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({
            "reply": "I am a helpful medical assistant. However, the administrator has not configured the AI API key yet, so my smart features are currently offline. Please contact the administrator to set GEMINI_API_KEY in the .env file!"
        }), 200

    try:
        genai.configure(api_key=api_key)
        # Using a model that is available usually. gemini-1.5-flash is fast and good.
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # System prompt setting if supported, or prepended to chat
        prompt = f"You are a helpful, professional, and empathetic medical assistant bot for 'Vanshi Care', a medical platform. Your job is to assist patients and doctors by answering general queries. Here is the user's message: {user_message}"
        
        response = model.generate_content(prompt)
        reply = response.text if response.text else "I didn't quite understand that."
        
        return jsonify({"reply": reply}), 200
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({"error": "Failed to process the message", "reply": "Oops! I encountered an error while thinking about my response. Please try again later."}), 500
