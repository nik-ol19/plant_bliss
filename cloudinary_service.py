
import cloudinary.uploader
from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


def allowed_image(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )
def valid_image_content(image_file):
    stream = getattr(image_file, "stream", image_file)

    try:
        stream.seek(0)

        with Image.open(stream) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                return False

            image.verify()

        stream.seek(0)
        return True

    except (UnidentifiedImageError, OSError, ValueError):
        stream.seek(0)
        return False
        
def upload_plant_image(image_file):

    filename = getattr(
        image_file,
        "filename",
        getattr(image_file, "name", "")
    )

    if not image_file or not allowed_image(filename):
        return "invalid_image"

    if not valid_image_content(image_file):
        return "invalid_image"

    try:
        result = cloudinary.uploader.upload(
            image_file,
            folder="plantcare"
        )

        return {
            "image_url": result["secure_url"],
            "public_id": result["public_id"]
        }

    except Exception as error:
        print(f"Cloudinary upload failed: {error}")
        return None

def delete_plant_image(public_id):
    try:
        result = cloudinary.uploader.destroy(public_id)

        return result.get("result") == "ok"

    except Exception as error:
        print(f"Cloudinary deletion failed: {error}")
        return False