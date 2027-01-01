from flask import Flask, render_template, request, redirect, url_for, flash
from plant_manager import (
    get_plant_count,
    validate_plant,
    delete_plant,
    update_plant,
    add_care_log,
    get_care_logs,
    get_all_care_tasks,
    get_care_schedules,
    add_care_schedule,
    update_care_schedule,
    get_care_schedule_history,
    get_scheduled_plant_count,
    get_plant_photos,
    upload_and_save_plant_photo,
    delete_plant_photo,
    get_growth_observations,
    add_growth_observation,
    delete_growth_observation,
    get_all_care_schedules
    )
from models import Plant, CareLog, CareSchedule, CareScheduleHistory, PlantPhoto, GrowthObservation, db

from datetime import datetime, date, timezone
from flask_migrate import Migrate
from dotenv import load_dotenv
from datetime import datetime

import os, cloudinary
load_dotenv()
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
@app.errorhandler(413)
def request_entity_too_large(error):
    flash(
        "Your photo is too large. Please upload an image smaller than 5 MB.",
        "error"
    )
    return redirect(request.referrer or url_for("home"))
app.config["SECRET_KEY"] = "plantcare-development-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql+psycopg2:///plantcare"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate = Migrate(app, db)

with app.app_context():
    result = db.session.execute(db.text("SELECT current_database()"))
    print("Connected to database:", result.scalar())



@app.route("/")
def home():
    tasks = get_all_care_tasks()

    return render_template(
        "index.html",
        plants=Plant.query.all(),
        total_plants=get_plant_count(),
        care_tasks=tasks,
        tasks_due=len(tasks["overdue"]) + len(tasks["due_today"]),
        scheduled_plants=get_scheduled_plant_count(),
        errors=[]
    )
@app.route("/care-schedule")
def care_schedule_page():
    care_schedules = get_all_care_schedules()

    return render_template(
        "care_schedule.html",
        care_schedules=care_schedules
    )
    
@app.route("/plants")
def plants_page():
    return render_template(
        "plants.html",
        plants=Plant.query.all()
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
            plants=Plant.query.all(),
            total_plants=get_plant_count(),
            care_tasks=get_all_care_tasks(),
            tasks_due=(
                len(get_all_care_tasks()["overdue"])
                + len(get_all_care_tasks()["due_today"])
            ),
            scheduled_plants=get_scheduled_plant_count(),
            errors=errors,
            form_data=request.form
        ), 400
       
    new_plant = Plant(
        name=name,
        location=location,
        care=care,
        emoji=emoji or "🌱"
    )

    db.session.add(new_plant)
    db.session.commit()

    flash("Plant added successfully!", "success")

    return redirect(url_for("home"))


@app.route("/delete-plant/<int:plant_id>", methods=["POST"])
def remove_plant(plant_id):
    delete_plant(plant_id)
    flash("Plant deleted successfully!", "success")
    return redirect(url_for("home"))


@app.route("/edit-plant/<int:plant_id>")
def edit_plant(plant_id):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return redirect(url_for("home"))

    return render_template("edit_plant.html", plant=plant)


@app.route("/plant/<int:plant_id>")
def plant_detail(plant_id):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return redirect(url_for("home"))

    care_logs = get_care_logs(plant_id)
    care_schedules = get_care_schedules(plant_id)
    care_schedule_history = get_care_schedule_history(plant_id)
    plant_photos = get_plant_photos(plant_id)
    growth_observations = get_growth_observations(plant_id)

    return render_template(
        "plant_detail.html",
        plant=plant,
        care_logs=care_logs,
        care_schedules=care_schedules,
        care_schedule_history=care_schedule_history,
        plant_photos=plant_photos,
        growth_observations=growth_observations
    )


@app.route("/plant/<int:plant_id>/photo", methods=["POST"])
def upload_plant_photo_route(plant_id):

    photo_file = request.files.get("photo")
    photo_date_value = request.form.get("photo_date", "").strip()
    notes = request.form.get("notes", "").strip()

    if not photo_file or photo_file.filename == "":
        flash("Please select a photo to upload.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    if not photo_date_value:
        flash("Please select a photo date.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    try:
        photo_date = datetime.strptime(
            photo_date_value,
            "%Y-%m-%d"
        ).date()
    except ValueError:
        flash("Please enter a valid photo date.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    photo = upload_and_save_plant_photo(
        plant_id=plant_id,
        image_file=photo_file,
        photo_date=photo_date,
        notes=notes or None
    )

    if photo == "invalid_image":
        flash(
            "Please upload a valid JPG, PNG, or WebP image.",
            "error"
    )

    elif photo == "upload_failed":
        flash("Photo upload failed. Please try again.", "error")

    elif photo == "not_found":
        if photo == "upload_failed":
            flash("Photo upload failed. Please try again.", "error")

    elif photo == "not_found":
        flash("Plant not found.", "error")

    elif photo == "database_error":
        flash("Photo could not be saved. Please try again.", "error")

    else:
        flash("Photo added to your journal!", "success")

    return redirect(url_for("plant_detail", plant_id=plant_id))



@app.route(
    "/plant/<int:plant_id>/growth",
    methods=["POST"]
)
def save_growth_observation(plant_id):
    observation_date_value = request.form.get(
        "observation_date", ""
    ).strip()

    height_value = request.form.get("height", "").strip()
    leaf_count_value = request.form.get("leaf_count", "").strip()
    notes = request.form.get("notes", "").strip()

    try:
        observation_date = date.fromisoformat(
            observation_date_value
        )
    except ValueError:
        flash("Please provide a valid observation date.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    try:
        height = float(height_value) if height_value else None
        leaf_count = int(leaf_count_value) if leaf_count_value else None

        if height is not None and height < 0:
            raise ValueError

        if leaf_count is not None and leaf_count < 0:
            raise ValueError

    except ValueError:
        flash("Please enter valid, non-negative growth measurements.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    observation = add_growth_observation(
        plant_id=plant_id,
        observation_date=observation_date,
        height=height,
        leaf_count=leaf_count,
        notes=notes
    )

    if observation == "not_found":
        flash("Plant not found.", "error")

    elif observation == "empty_observation":
        flash("Please enter at least one growth detail.", "error")

    else:
        flash("Growth observation saved!", "success")

    return redirect(url_for("plant_detail", plant_id=plant_id))
@app.route(
    "/plant/<int:plant_id>/photo/<int:photo_id>/delete",
    methods=["POST"]
)
def delete_plant_photo_route(plant_id, photo_id):

    photo = PlantPhoto.query.filter_by(
        id=photo_id,
        plant_id=plant_id
    ).first()

    if not photo:
        flash("Photo not found.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    result = delete_plant_photo(photo_id)

    if result == "success":
        flash("Photo deleted successfully.", "success")

    elif result == "cloudinary_error":
        flash("Photo could not be deleted. Please try again.", "error")

    else:
        flash("Something went wrong while deleting the photo.", "error")

    return redirect(url_for("plant_detail", plant_id=plant_id))

@app.route(
    "/plant/<int:plant_id>/growth/<int:observation_id>/delete",
    methods=["POST"]
)
def delete_growth_observation_route(plant_id, observation_id):

    observation = db.session.get(
        GrowthObservation,
        observation_id
    )

    if not observation or observation.plant_id != plant_id:
        flash("Growth observation not found.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    result = delete_growth_observation(observation_id)

    if result == "success":
        flash("Growth observation deleted successfully!", "success")
    else:
        flash("Something went wrong while deleting the observation.", "error")

    return redirect(url_for("plant_detail", plant_id=plant_id))

@app.route("/plant/<int:plant_id>/care-log", methods=["POST"])
def save_care_log(plant_id):
    care_type = request.form.get("care_type", "").strip()
    notes = request.form.get("notes", "").strip()
    date_value = request.form.get("date_performed", "").strip()

    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return redirect(url_for("home"))

    if not care_type:
        flash("Please select a care activity.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    date_performed = None

    if date_value:
        date_performed = datetime.combine(
            datetime.fromisoformat(date_value).date(),
            datetime.min.time(),
            tzinfo=timezone.utc
        )

    add_care_log(
        plant_id,
        care_type,
        notes or None,
        date_performed
    )

    flash("Care activity recorded!", "success")

    return redirect(url_for("plant_detail", plant_id=plant_id))

@app.route("/plant/<int:plant_id>/care-schedule", methods=["POST"])
def save_care_schedule(plant_id):

    care_type = request.form.get("care_type", "").strip()
    interval_value = request.form.get("interval_days", "").strip()
    confirm_override = request.form.get("confirm_override") == "true"
    change_reason = request.form.get("change_reason", "").strip()


    if care_type == "Other":
        care_type = request.form.get("custom_care_type", "").strip()

    if not care_type or not interval_value:
        flash("Please complete all required fields.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    try:
        interval_days = int(interval_value)
    except ValueError:
        flash("Please enter a valid number of days.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    result = add_care_schedule(
    plant_id,
    care_type,
    interval_days,
    change_reason=change_reason,
    confirm_override=confirm_override
    )

    if result == "success":
        flash("Care schedule created successfully!", "success")

    elif result == "confirmation_required":
        flash("This plant already has this care schedule. Confirmation is required to override it.", "error")

    elif result == "not_found":
        flash("Plant not found.", "error")

    elif result == "invalid_interval":
        flash("The interval must be greater than zero.", "error")

    return redirect(url_for("plant_detail", plant_id=plant_id))
@app.route(
    "/plant/<int:plant_id>/care-schedule/<int:schedule_id>/update",
    methods=["POST"]
)
def update_care_schedule_route(plant_id, schedule_id):

    interval_value = request.form.get("interval_days", "").strip()
    change_reason = request.form.get("change_reason", "").strip()

    try:
        interval_days = int(interval_value)
    except ValueError:
        flash("Please enter a valid number of days.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    if not change_reason:
        flash("Please provide a reason for changing the schedule.", "error")
        return redirect(url_for("plant_detail", plant_id=plant_id))

    result = update_care_schedule(
        plant_id,
        schedule_id,
        interval_days,
        change_reason
    )

    if result == "success":
        flash("Care schedule updated successfully!", "success")

    elif result == "not_found":
        flash("Care schedule not found.", "error")

    elif result == "invalid_interval":
        flash("The interval must be greater than zero.", "error")

    elif result == "unchanged":
        flash("The new interval is the same as the existing interval.", "error")

    return redirect(url_for("plant_detail", plant_id=plant_id))

@app.route("/update-plant/<int:plant_id>", methods=["POST"])
def save_plant(plant_id):
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    care = request.form.get("care", "").strip()
    emoji = request.form.get("emoji", "🌱").strip()

    errors = validate_plant(
        name,
        location,
        care,
        emoji,
        exclude_plant_id=plant_id
    )

    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return redirect(url_for("home"))

    if errors:
        return render_template(
            "edit_plant.html",
            plant={
                "id": plant.id,
                "name": name,
                "location": location,
                "care": care,
                "emoji": emoji or "🌱"
        },
        errors=errors
    ), 400

    updated_data = {
        "name": name,
        "location": location,
        "care": care,
        "emoji": emoji or "🌱"
    }

    update_plant(plant_id, updated_data)
    flash("Plant edited successfully!", "success")

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
