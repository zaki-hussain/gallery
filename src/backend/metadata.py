import hashlib

from PIL import Image as PILImage
from exif import Image
from plum.exceptions import UnpackError


class GetMetadata:
    def __init__(self, image_path):
        self.image_path = image_path

        self.thumbnail_path = None
        self.generate_thumbnail(self.image_path)

        try:
            with open(self.image_path, "rb") as f:
                exif = Image(f)
        except UnpackError:
            self.device_taken_on = None
            self.date_and_time_taken = None
            self.longitude = None
            self.latitude = None
            return

        if not exif.has_exif:
            self.device_taken_on = None
            self.date_and_time_taken = None
            self.longitude = None
            self.latitude = None
            return

        self.device_taken_on = exif.get("model")
        self.date_and_time_taken = exif.get("datetime_original")
        longitude = exif.get("gps_longitude")
        longitude_ref = exif.get("gps_longitude_ref")
        latitude = exif.get("gps_latitude")
        latitude_ref = exif.get("gps_latitude_ref")
        # This gets all the relevant metadata from Exif of the image
        self.longitude = None
        self.latitude = None
        # These 2 need to be initialised for the method below
        self.long_lat_converter(latitude, latitude_ref, longitude,
                                longitude_ref)
        # This is to convert the longitude and latitude from degrees,
        # minutes, and seconds, to just degrees as a decimal

    def long_lat_converter(self, latitude, latitude_ref, longitude,
                           longitude_ref):
        if longitude is not None:  # In case it doesn't have location data
            self.longitude = round(
                longitude[0] + longitude[1] / 60 + longitude[2] / 3600, 6)
            if longitude_ref == "W":  # This means that the longitude should
                # be negative
                self.longitude *= -1

        if latitude is not None:  # In case it doesn't have location data
            self.latitude = round(
                latitude[0] + latitude[1] / 60 + latitude[2] / 3600, 6)
            if latitude_ref == "S":  # This means that the longitude should
                # be negative
                self.latitude *= -1

    def values(self):
        return [self.image_path, self.thumbnail_path, self.date_and_time_taken,
                self.longitude, self.latitude, self.device_taken_on, None,
                False]

    def generate_thumbnail(self, image_path):
        with PILImage.open(image_path) as img:
            dimension = min(img.width, img.height)
            img = img.convert("RGB")  # Prevents issues with RGBA images
            img = img.crop((0.5 * (img.width - dimension),
                            0.5 * (img.height - dimension),
                            0.5 * (img.width + dimension),
                            0.5 * (img.height + dimension)))
            img = img.resize((256, 256))  # 256px uses less memory and storage
            self.thumbnail_path = "resources/thumbnails/" + hashlib.md5(
                image_path.encode()).hexdigest() + ".jpg"
            # md5 is used because it's fast and has a low chance of collision
            img.save(self.thumbnail_path, "JPEG")
