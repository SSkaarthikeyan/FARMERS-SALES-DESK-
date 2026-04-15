from flask_sqlalchemy import SQLAlchemy
from flask import Flask
import os

app = Flask(__name__)

# Database path setup — using SQLite for simplicity
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "farmers_market.db")

# Configure SQLAlchemy
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db = SQLAlchemy(app)

# Example model — Farmers
class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))
    contact = db.Column(db.String(50))
    crops = db.Column(db.String(200))  # comma-separated list of crops

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("✅ Database and Farmer table created successfully!")
