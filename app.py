 
from flask import Flask, render_template, request, redirect, url_for
from plant_manager import plants, get_plant_count
app = Flask(__name__)




@app.route("/")
def home():
    return render_template(
        "index.html",
        plants=plants,
        total_plants=get_plant_count()
    )

@app.route("/add-plant", methods=["POST"])
def add_plant():
    name = request.form.get("name")
    location = request.form.get("location")
    care = request.form.get("care")
    emoji = request.form.get("emoji")

    new_plant = {
        "name": name,
        "location": location,
        "care": care,
        "emoji": emoji
    }

    plants.append(new_plant)

    return redirect(url_for("home"))
    
if __name__ == "__main__":
    app.run(debug=True)
