from models import Plant, CareLog, CareSchedule, db
from datetime import datetime, timezone, timedelta

def get_plant_count():
    return Plant.query.count()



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

def add_care_schedule(plant_id, care_type, interval_days):
    plant = db.session.get(Plant, plant_id)

    if plant is None:
        return False

    new_schedule = CareSchedule(
        plant_id=plant.id,
        care_type=care_type,
        interval_days=interval_days
    )

    db.session.add(new_schedule)
    db.session.commit()

    return True