 
from flask import Flask, render_template
from plant_manager import plants

app = Flask(__name__)


# Temporary plant data
plants = [
    {
        "name": "Monstera Deliciosa",
        "location": "Living Room",
        "care": "Water in 2 days",
        "emoji": "🌿"
    },
    {
        "name": "Alocasia Polly",
        "location": "Bedroom",
        "care": "Water today",
        "emoji": "🪴"
    },
    {
        "name": "Golden Pothos",
        "location": "Kitchen",
        "care": "Water in 4 days",
        "emoji": "🌱"
    },
    {
        "name": "Alocasia Melo",
        "location": "Living room",
        "care": "water next week",
        "emoji": "🍃 "
    }   
]

@app.route("/")
def home():
    return render_template("index.html", plants=plants)


if __name__ == "__main__":
    app.run(debug=True)
