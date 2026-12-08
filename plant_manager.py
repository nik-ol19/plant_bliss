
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
        "location": "Living Room",
        "care": "Water next week",
        "emoji": "🍃"
    },
    {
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
