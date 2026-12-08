 
from flask import Flask, render_template, request, redirect, url_for
from plant_manager import plants, get_plant_count, validate_plant, delete_plant, update_plant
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


@app.route("/delete-plant/<int:plant_id>", methods=["POST"])
def remove_plant(plant_id):
    delete_plant(plant_id)
    return redirect(url_for("home"))


@app.route("/edit-plant/<int:plant_id>")
def edit_plant(plant_id):
    plant = next(
        (item for item in plants if item["id"] == plant_id),
        None
    )

    if plant is None:
        return redirect(url_for("home"))

    return render_template("edit_plant.html", plant=plant)


@app.route("/update-plant/<int:plant_id>", methods=["POST"])
def save_plant(plant_id):
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    care = request.form.get("care", "").strip()
    emoji = request.form.get("emoji", "🌱").strip()

    updated_data = {
        "name": name,
        "location": location,
        "care": care,
        "emoji": emoji or "🌱"
    }

    update_plant(plant_id, updated_data)

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
