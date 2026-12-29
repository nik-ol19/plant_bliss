
import cloudinary.uploader


def upload_plant_image(image_file):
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
