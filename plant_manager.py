
plants = [
    {
        "id": 1,
        "name": "Monstera Deliciosa",
        "location": "Living Room",
        "care": "Water in 2 days",
        "emoji": "🌿"
    },
    {
        "id": 2,
        "name": "Alocasia Polly",
        "location": "Bedroom",
        "care": "Water today",
        "emoji": "🪴"
    },
    {
        "id": 3,
        "name": "Golden Pothos",
        "location": "Kitchen",
        "care": "Water in 4 days",
        "emoji": "🌱"
    },
    {
        "id": 4,
        "name": "Alocasia Melo",
        "location": "Living Room",
        "care": "Water next week",
        "emoji": "🍃"
    },
    {
        "id": 5,
        "name": "Bird of Paridise",
        "location": "Outside",
        "care": "Water Tomorrow",
        "emoji": "☘️"  
    }
]

def get_plant_count():
    return len(plants)


def validate_plant(name, location, care, emoji):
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
        for plant in plants:
            if (
                plant["name"].casefold() == name.strip().casefold()
                and plant["location"].casefold() == location.strip().casefold()
            ):
                errors.append("This plant already exists in this location.")
                break

    return errors

def delete_plant(plant_id):
    for plant in plants:
        if plant["id"] == plant_id:
            plants.remove(plant)
            return True

    return False


def update_plant(plant_id, updated_data):
    for plant in plants:
        if plant["id"] == plant_id:
            plant.update(updated_data)
            return True

    return False
