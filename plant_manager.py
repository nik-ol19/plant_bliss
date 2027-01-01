from models import Plant, PlantPhoto, CareLog, CareSchedule, CareScheduleHistory, GrowthObservation, db
from datetime import datetime, timezone, timedelta
from cloudinary_service import upload_plant_image, delete_plant_image

def get_plant_count():
    return Plant.query.count()

def add_plant_photo(plant_id, image_url, public_id, photo_date, notes=None):
    plant = Plant.query.get(plant_id)

    if not plant:
        return "not_found"

    new_photo = PlantPhoto(
        plant_id=plant_id,
        image_url=image_url,
        public_id=public_id,
        photo_date=photo_date,
        notes=notes
    )

    db.session.add(new_photo)
    db.session.commit()

    return new_photo


def upload_and_save_plant_photo(
    plant_id,
    image_file,
    photo_date,
    notes=None
):
    upload_result = upload_plant_image(image_file)

    if upload_result == "invalid_image":
        return "invalid_image"

    if not upload_result:
        return "upload_failed"

    try:
        photo = add_plant_photo(
            plant_id=plant_id,
            image_url=upload_result["image_url"],
            public_id=upload_result["public_id"],
            photo_date=photo_date,
            notes=notes
        )

        if photo == "not_found":
            return "not_found"

        return photo

    except Exception as error:
        db.session.rollback()
        print(f"Photo database save failed: {error}")
        return "database_error"

def get_plant_photos(plant_id):
    return PlantPhoto.query.filter_by(
        plant_id=plant_id
    ).order_by(
        PlantPhoto.photo_date.desc()
    ).all()

def delete_plant_photo(photo_id):
    photo = db.session.get(PlantPhoto, photo_id)

    if not photo:
        return "not_found"

    cloudinary_deleted = delete_plant_image(photo.public_id)

    if not cloudinary_deleted:
        return "cloudinary_error"

    db.session.delete(photo)
    db.session.commit()

    return "success"

def validate_plant(name, location, care, emoji, exclude_plant_id=None):
    errors = []

    # Check required fields
    if not name or not name.strip():
        errors.append("Plant name is required.")

    if not location or not location.strip():
        errors.append("Plant location is required.")

    if not care or not care.strip():
        errors.append("Care instructions are required.")

    # Check maximum lengths
    if name and len(name.strip()) > 100:
        errors.append("Plant name cannot exceed 100 characters.")

    if location and len(location.strip()) > 100:
        errors.append("Location cannot exceed 100 characters.")

    if care and len(care.strip()) > 250:
        errors.append("Care instructions cannot exceed 250 characters.")

    # Check for duplicates
    if name and location:
        duplicate = Plant.query.filter(
            db.func.lower(Plant.name) == name.strip().lower(),
            db.func.lower(Plant.location) == location.strip().lower()
        ).first()

        if duplicate and duplicate.id != exclude_plant_id:
            errors.append("This plant already exists in this location.")

    return errors


def delete_plant(plant_id):
    
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return False

    db.session.delete(plant)
    db.session.commit()

    return True


def update_plant(plant_id, updated_data):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return False

    plant.name = updated_data["name"]
    plant.location = updated_data["location"]
    plant.care = updated_data["care"]
    plant.emoji = updated_data["emoji"]

    db.session.commit()

    return True


def add_care_log(plant_id, care_type, notes=None, date_performed=None):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return False

    new_log = CareLog(
        plant_id=plant.id,
        care_type=care_type,
        notes=notes,
        date_performed=date_performed or datetime.now(timezone.utc)
    )

    db.session.add(new_log)
    db.session.commit()

    return True

def get_care_logs(plant_id):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return []

    return CareLog.query.filter_by(
        plant_id=plant_id
    ).order_by(
        CareLog.date_performed.desc()
    ).all()

def add_care_schedule(
    plant_id,
    care_type,
    interval_days,
    change_reason=None,
    confirm_override=False
):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return "not_found"

    if not isinstance(interval_days, int) or interval_days <= 0:
        return "invalid_interval"

    existing_schedule = CareSchedule.query.filter_by(
        plant_id=plant_id,
        care_type=care_type
    ).first()

    if existing_schedule and not confirm_override:
        return "confirmation_required"

    try:
        if existing_schedule:
            history_entry = CareScheduleHistory(
                plant_id=plant_id,
                schedule_id=existing_schedule.id,
                care_type=care_type,
                old_interval_days=existing_schedule.interval_days,
                new_interval_days=interval_days,
                change_reason=change_reason or "Schedule overridden"
            )

            existing_schedule.interval_days = interval_days

        else:
            new_schedule = CareSchedule(
                plant_id=plant_id,
                care_type=care_type,
                interval_days=interval_days
            )

            db.session.add(new_schedule)
            db.session.flush()

            history_entry = CareScheduleHistory(
                plant_id=plant_id,
                schedule_id=new_schedule.id,
                care_type=care_type,
                old_interval_days=None,
                new_interval_days=interval_days,
                change_reason=change_reason or "Initial schedule"
            )

        db.session.add(history_entry)
        db.session.commit()

        return "success"

    except Exception:
        db.session.rollback()
        raise

def update_care_schedule(
    plant_id,
    schedule_id,
    interval_days,
    change_reason
):
    schedule = CareSchedule.query.filter_by(
        id=schedule_id,
        plant_id=plant_id
    ).first()

    if schedule is None:
        return "not_found"

    if type(interval_days) is not int or interval_days <= 0:
        return "invalid_interval"

    if interval_days == schedule.interval_days:
        return "unchanged"

    try:
        history_entry = CareScheduleHistory(
            plant_id=plant_id,
            schedule_id=schedule.id,
            care_type=schedule.care_type,
            old_interval_days=schedule.interval_days,
            new_interval_days=interval_days,
            change_reason=change_reason
        )

        schedule.interval_days = interval_days

        db.session.add(history_entry)
        db.session.commit()

        return "success"

    except Exception:
        db.session.rollback()
        raise

def get_care_schedules(plant_id):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return []

    return CareSchedule.query.filter_by(
        plant_id=plant_id
    ).all()

def get_all_care_schedules():
    return CareSchedule.query.join(Plant).order_by(
        Plant.name,
        CareSchedule.care_type
    ).all()
    
def get_next_care_date(plant_id, care_type):
    schedule = CareSchedule.query.filter_by(
        plant_id=plant_id,
        care_type=care_type
    ).first()

    if schedule is None:
        return None

    latest_log = CareLog.query.filter_by(
        plant_id=plant_id,
        care_type=care_type
    ).order_by(
        CareLog.date_performed.desc()
    ).first()

    if latest_log:
        last_care_date = latest_log.date_performed
    else:
        last_care_date = schedule.date_created

    return last_care_date + timedelta(
        days=schedule.interval_days
    )
def get_care_status(next_care_date):
    today = datetime.now(timezone.utc).date()
    due_date = next_care_date.date()

    if due_date < today:
        return "overdue"

    elif due_date == today:
        return "due today"

    else:
        return "upcoming"



def get_scheduled_plant_count():
    """Return the number of distinct plants with at least one care schedule."""
    return db.session.query(
        db.func.count(db.distinct(CareSchedule.plant_id))
    ).scalar() or 0


def get_all_care_tasks():
    tasks = {
        "overdue": [],
        "due_today": [],
        "upcoming": []
    }

    schedules = CareSchedule.query.all()

    for schedule in schedules:
        next_date = get_next_care_date(
            schedule.plant_id,
            schedule.care_type
        )

        if next_date is None:
            continue

        status = get_care_status(next_date)
        status_key = status.replace(" ", "_")

        task = {
            "plant_id": schedule.plant_id,
            "plant_name": schedule.plant.name,
            "care_type": schedule.care_type,
            "next_date": next_date
        }

        tasks[status_key].append(task)

    return tasks

def get_care_schedule_history(plant_id):
    return CareScheduleHistory.query.filter_by(
        plant_id=plant_id
    ).order_by(
        CareScheduleHistory.changed_at.desc()
    ).all()

def add_growth_observation(
    plant_id,
    observation_date,
    height=None,
    leaf_count=None,
    notes=None
):
    plant = db.session.get(Plant, plant_id)

    if not plant:
        return "not_found"

    if height is None and leaf_count is None and not (notes and notes.strip()):
        return "empty_observation"

    new_observation = GrowthObservation(
        plant_id=plant_id,
        observation_date=observation_date,
        height=height,
        leaf_count=leaf_count,
        notes=notes.strip() if notes else None
    )

    db.session.add(new_observation)
    db.session.commit()

    return new_observation


def get_growth_observations(plant_id):
    return GrowthObservation.query.filter_by(
        plant_id=plant_id
    ).order_by(
        GrowthObservation.observation_date.desc()
    ).all()

def delete_growth_observation(observation_id):
    observation = db.session.get(
        GrowthObservation,
        observation_id
    )

    if not observation:
        return "not_found"

    db.session.delete(observation)
    db.session.commit()

    return "success"

def get_growth_observations(plant_id):
    return GrowthObservation.query.filter_by(
        plant_id=plant_id
    ).order_by(
        GrowthObservation.observation_date.desc(),
        GrowthObservation.id.desc()
    ).all()