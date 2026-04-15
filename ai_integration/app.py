from flask import Flask, request, jsonify, send_from_directory
import os
from flask_cors import CORS
import numpy as np
import joblib
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


# --- Flask setup ---
app = Flask(__name__, static_folder="../frontend", template_folder="../frontend")
CORS(app)

# --- Database setup ---
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///farmers_market.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# --- Load model and scaler ---
model_path = os.path.join(os.path.dirname(__file__), "hybrid_crop_model.pkl")
ridge, svm, scaler = joblib.load(model_path)
print("✅ Hybrid AI model and scaler loaded successfully!")
# --- Farmer table model ---
class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))
    contact = db.Column(db.String(50))
    crops = db.Column(db.String(200))

class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(300), nullable=False)
    date = db.Column(db.String(50), nullable=False)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    notice = db.Column(db.String(300), default="No current announcements")

# --- ROUTES ---
@app.route("/")
def home():
    return send_from_directory("../frontend", "home.html")

@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory("../frontend", filename)

# --- PREDICTION ROUTE ---
@app.route("/predict", methods=["POST"])
def predict_crop():
    try:
        # Get data from frontend
        data = request.get_json(force=True)
        print("\n📥 Received data:", data)

        # Extract features from frontend input
        features = np.array([[ 
            float(data["N"]), 
            float(data["P"]), 
            float(data["K"]), 
            float(data["temperature"]), 
            float(data["humidity"]), 
            float(data["ph"]), 
            float(data["rainfall"]) 
        ]])
        print("✅ Features array:", features)

        # Scale features
        scaled = scaler.transform(features)
        print("✅ Scaled features shape:", scaled.shape)

        # Predict using Ridge model
        ridge_out = ridge.predict(scaled)
        print("✅ Ridge model output:", ridge_out)

        # --- Hybrid Handling ---
        if isinstance(ridge_out[0], (np.float64, float, int)):
            # Ridge gives numeric output (use in hybrid model)
            ridge_out = ridge_out.reshape(-1, 1)
            hybrid_input = np.hstack((scaled, ridge_out))
            print("✅ Hybrid input shape:", hybrid_input.shape)

            predicted_crop = svm.predict(hybrid_input)[0]
            print("🌾 Hybrid predicted crop:", predicted_crop)
        else:
            # Ridge directly gives crop name (string)
            predicted_crop = str(ridge_out[0])
            print("🌾 Ridge predicted crop (direct):", predicted_crop)

        # --- Simulated market demand data ---
        demand_trend = {
            "rice": ("High", "Rising Market"),
            "wheat": ("Medium", "Stable Prices"),
            "maize": ("Low", "Declining Demand"),
            "sugarcane": ("High", "Strong Export Potential"),
            "cotton": ("Moderate", "Stable Demand"),
            "orange": ("High", "Growing Demand for Juices"),
            "banana": ("High", "Expanding Domestic Consumption"),
            "mango": ("Medium", "Seasonal Price Variation"),
            "coffee": ("High", "Increasing Export Demand"),
            "tea": ("Moderate", "Stable International Demand")
        }

        # Get demand and trend for predicted crop
        demand, trend = demand_trend.get(predicted_crop.lower(), ("Moderate", "Stable Outlook"))


        # Send response to frontend
        return jsonify({
            "crop": predicted_crop,
            "demand": demand,
            "trend": trend
        })

    except Exception as e:
        print("❌ ERROR during prediction:", str(e))
        return jsonify({"error": str(e)}), 500
@app.route('/add_farmer', methods=['POST'])
def add_farmer_entry():
    data = request.get_json()
    try:
        new_farmer = Farmer(
            name=data.get('name'),
            location=data.get('location'),
            contact=data.get('contact'),
            crops=data.get('crops')
        )
        db.session.add(new_farmer)
        db.session.commit()
        return jsonify({"message": "Farmer added successfully!"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# Get all farmers
@app.route('/farmers', methods=['GET'])
def get_farmer_list():
    farmers = Farmer.query.all()
    farmer_list = [
        {
            "id": f.id,
            "name": f.name,
            "location": f.location,
            "contact": f.contact,
            "crops": f.crops
        }
        for f in farmers
    ]
    return jsonify(farmer_list), 200
@app.route("/get_notice")
def get_notice():
    notice = Notice.query.order_by(Notice.id.desc()).first()
    if notice:
        return jsonify({"notice": notice.message})
    else:
        return jsonify({"notice": "No announcements yet."})


@app.route("/update_notice", methods=["POST"])
def update_notice():
    data = request.get_json()

    new_notice = Notice(
        message=data.get("notice"),
        date=datetime.now().strftime("%d-%m-%Y %H:%M")
    )

    db.session.add(new_notice)
    db.session.commit()

    return jsonify({"message": "Notice updated successfully!"})

# Add a Notice
@app.route('/add_notice', methods=['POST'])
def add_notice():
    data = request.get_json()
    try:
        new_notice = Notice(
            message=data.get('message'),
            date=data.get('date')
        )
        db.session.add(new_notice)
        db.session.commit()
        return jsonify({"message": "Notice added successfully!"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# Get all Notices
@app.route('/notices', methods=['GET'])
def get_notices():
    notices = Notice.query.all()
    notice_list = [
        {"id": n.id, "message": n.message, "date": n.date}
        for n in notices
    ]
    return jsonify(notice_list), 200

@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "message": "Username already exists"}), 409

    new_user = User(username=username, password=password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"success": True, "message": "Signup successful!"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username, password=password).first()

    if not user:
        return jsonify({"success": False, "message": "Invalid username or password"}), 401

    return jsonify({"success": True, "message": "Login successful!", "farmer_id": user.id})

# Optional: Delete a farmer by ID
@app.route('/delete_farmer/<int:id>', methods=['DELETE'])
def delete_farmer_entry(id):
    farmer = Farmer.query.get(id)
    if not farmer:
        return jsonify({"error": "Farmer not found"}), 404
    db.session.delete(farmer)
    db.session.commit()
    return jsonify({"message": "Farmer deleted successfully!"}), 200


# --- MAIN ENTRY POINT ---
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
