"""Cloudinary storage for public Tech Ecosystem speaker images."""

from pathlib import PurePosixPath

import cloudinary.api
import cloudinary.exceptions
import cloudinary.uploader
import cloudinary.utils
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinarySpeakerImageStorage(Storage):
    """Store speaker images as public Cloudinary image assets."""

    prefix = "tech-ecosystem"

    def _save(self, name, content):
        suffix = PurePosixPath(name).suffix.lower().lstrip(".")
        public_id = str(PurePosixPath(self.prefix) / PurePosixPath(name).with_suffix(""))
        if hasattr(content, "seek"):
            content.seek(0)
        result = cloudinary.uploader.upload(
            content,
            public_id=public_id,
            resource_type="image",
            overwrite=False,
            unique_filename=False,
            use_filename=False,
            tags=["tech-ecosystem-speakers"],
        )
        stored_suffix = result.get("format") or suffix
        return f"{result['public_id']}.{stored_suffix}" if stored_suffix else result["public_id"]

    def url(self, name):
        public_id = str(PurePosixPath(name).with_suffix(""))
        suffix = PurePosixPath(name).suffix.lower().lstrip(".")
        return cloudinary.utils.cloudinary_url(
            public_id,
            format=suffix or None,
            secure=True,
        )[0]

    def delete(self, name):
        public_id = str(PurePosixPath(name).with_suffix(""))
        cloudinary.uploader.destroy(
            public_id,
            resource_type="image",
            type="upload",
            invalidate=True,
        )

    def exists(self, name):
        public_id = str(PurePosixPath(name).with_suffix(""))
        try:
            cloudinary.api.resource(public_id, resource_type="image", type="upload")
            return True
        except cloudinary.exceptions.NotFound:
            return False

    def listdir(self, path):
        return [], []
