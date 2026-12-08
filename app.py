 
from flask import Flask, render_template, request, redirect, url_for
from plant_manager import plants, get_plant_count, validate_plant
app = Flask(__name__)




@app.route("/")
def home():
    return render_template(
        "index.html",
        plants=plants,
        total_plants=get_plant_count(),
        errors=[]
    )

@app.route("/add-plant", methods=["POST"])
def add_plant():
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    care = request.form.get("care", "").strip()
    emoji = request.form.get("emoji", "🌱").strip()

    errors = validate_plant(name, location, care, emoji)

    if errors:
        return render_template(
            "index.html",
            plants=plants,
            total_plants=get_plant_count(),
            errors=errors,
            form_data=request.form
        ), 400

    new_plant = {
        "name": name,
        "location": location,
        "care": care,
        "emoji": emoji or "🌱"
    }

    plants.append(new_plant)

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
