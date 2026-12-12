"""Private Cloudinary storage for Hackathon proposals.

Proposal files are uploaded as authenticated raw assets. The application only
downloads them through its staff-only view; no public media URL is generated.
"""

from os.path import basename
from time import time
from urllib.request import urlopen

import cloudinary.api
import cloudinary.exceptions
import cloudinary.uploader
import cloudinary.utils
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinaryPrivateProposalStorage(Storage):
    """Persist PDFs remotely while keeping their delivery authenticated."""

    def _save(self, name, content):
        if hasattr(content, "seek"):
            content.seek(0)
        result = cloudinary.uploader.upload(
            content,
            public_id=name,
            resource_type="raw",
            type="authenticated",
            overwrite=False,
            unique_filename=False,
            use_filename=False,
        )
        return result["public_id"]

    def _open(self, name, mode="rb"):
        if mode not in ("rb", "r"):
            raise ValueError("Proposal files are read-only through this storage.")
        url = cloudinary.utils.private_download_url(
            name,
            "pdf",
            resource_type="raw",
            type="authenticated",
            expires_at=int(time()) + 300,
        )
        with urlopen(url, timeout=30) as response:
            return ContentFile(response.read(), name=basename(name))

    def delete(self, name):
        cloudinary.uploader.destroy(
            name,
            resource_type="raw",
            type="authenticated",
            invalidate=True,
        )

    def exists(self, name):
        try:
            cloudinary.api.resource(
                name,
                resource_type="raw",
                type="authenticated",
            )
            return True
        except cloudinary.exceptions.NotFound:
            return False

    def size(self, name):
        info = cloudinary.api.resource(
            name,
            resource_type="raw",
            type="authenticated",
        )
        return info["bytes"]

    def url(self, name):
        raise ValueError("Hackathon proposal files do not have public URLs.")

    def listdir(self, path):
        return [], []
