# Flask Web Server & Core API for Mechanic AI Chatbot
import os
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
# Load local environment configurations
load_dotenv()
from vehicles import get_vehicle_brands, get_vehicle_models, get_vehicle_specs, get_maintenance_schedule
from expert_system import generate_chatbot_response, DIAGNOSTIC_RULES
app = Flask(__name__)
# Interactive Wizard Questions Decision Tree
WIZARD_TREE = {
    "start": {
        "question": "Which area of the vehicle is experiencing issues?",
        "options": [
            {"label": "🛑 Brakes & Braking System", "next": "brakes"},
            {"label": "🔥 Engine & Performance", "next": "engine"},
            {"label": "⚡ Electrical, Starter, or Battery", "next": "electrical"},
            {"label": "🏎️ Steering, Suspension, or Alignment", "next": "steering"}
        ]
    },
    "brakes": {
        "question": "What is the primary symptom you are experiencing with the brakes?",
        "options": [
            {"label": "🔊 High-pitched squeal or squeak during braking", "diagnosis": "brake_squeaking"},
            {"label": "🪵 Harsh metallic scraping or grinding noise", "diagnosis": "brake_grinding"}
        ]
    },
    "engine": {
        "question": "What primary engine symptom are you noticing?",
        "options": [
            {"label": "🌡️ Engine running extremely hot / steam from under hood", "diagnosis": "engine_overheating"},
            {"label": "🫨 Engine shaking, sputtering, or flashing Check Engine Light", "diagnosis": "engine_misfire"},
            {"label": "💧 Dark brown/black fluid puddle or burning oil smell", "diagnosis": "oil_leak"}
        ]
    },
    "electrical": {
        "question": "What happens when you try to start the vehicle?",
        "options": [
            {"label": "🔊 Rapid clicking noise but engine won't crank", "diagnosis": "dead_battery"},
            {"label": "🔋 Car is completely silent / dim headlights and dashboard", "diagnosis": "dead_battery"}
        ]
    },
    "steering": {
        "question": "What behavior are you experiencing while driving?",
        "options": [
            {"label": "🛣️ Vehicle drifts/pulls to one side or steering wheel shakes", "diagnosis": "suspension_pulling"}
        ]
    }
}
@app.route('/')
def home():
    """Renders the main dashboard interface."""
    return render_template('index.html')

@app.route('/game')
def game():
    """Renders the browser-based racing AI game."""
    return render_template('game.html')

@app.route('/api/chat', methods=['POST'])
@app.route('/chat', methods=['POST'])
def chat():
    """Handles chatbot queries, performing natural language vehicle and symptom parsing."""
    data = request.json or {}
    user_message = data.get("message", "").strip()
    
    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400
        
    response = generate_chatbot_response(user_message)
    return jsonify(response)
@app.route('/api/brands', methods=['GET'])
def get_brands():
    """API endpoint to get list of supported brands."""
    return jsonify({"brands": get_vehicle_brands()})
@app.route('/api/models/<brand>', methods=['GET'])
def get_models(brand):
    """API endpoint to get models for a brand."""
    models = get_vehicle_models(brand)
    return jsonify({"models": models})
@app.route('/api/specs/<brand>/<model>', methods=['GET'])
def get_specs(brand, model):
    """API endpoint to get vehicle specifications."""
    specs = get_vehicle_specs(brand, model)
    if specs:
        # Avoid circular dependencies or sending raw schedule in specs directly
        specs_clean = specs.copy()
        if "maintenance_schedule" in specs_clean:
            del specs_clean["maintenance_schedule"]
        return jsonify({"specs": specs_clean})
    return jsonify({"error": "Vehicle not found"}), 404
@app.route('/api/maintenance/<brand>/<model>/<int:mileage>', methods=['GET'])
def get_maintenance(brand, model, mileage):
    """API endpoint to get custom maintenance schedule recommendations."""
    schedule = get_maintenance_schedule(brand, model, mileage)
    return jsonify({"schedule": schedule})
@app.route('/api/wizard/step', methods=['POST'])
def wizard_step():
    """Powers the interactive diagnostic decision tree step by step."""
    data = request.json or {}
    node_id = data.get("node", "start")
    
    node = WIZARD_TREE.get(node_id)
    if not node:
        return jsonify({"error": "Invalid wizard step"}), 400
        
    return jsonify(node)
@app.route('/api/wizard/diagnose/<diagnosis_key>', methods=['GET'])
def wizard_diagnose(diagnosis_key):
    """Fetches the diagnostic report directly when completing the wizard."""
    diagnosis = DIAGNOSTIC_RULES.get(diagnosis_key)
    if not diagnosis:
        return jsonify({"error": "Diagnosis report not found"}), 404
        
    return jsonify({"diagnosis": diagnosis})
if __name__ == '__main__':
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if groq_key:
        print("🤖 [GROQ API DETECTED] Running in Groq advanced AI mode.")
    elif gemini_key:
        print("🤖 [GEMINI API DETECTED] Running in advanced AI reasoning mode.")
    else:
        print("🔌 [LOCAL ENGINE ACTIVE] Running in local fallback diagnostic mode.")

    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    print(f"AI Mechanic Chatbot Server is starting up on http://127.0.0.1:{port}...")
    app.run(debug=debug, port=port)
