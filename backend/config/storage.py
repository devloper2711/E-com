import os
import posixpath
import urllib.request
import uuid

import cloudinary
import cloudinary.api
import cloudinary.uploader
import cloudinary.utils
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.avif', '.bmp', '.ico', '.svg'}
VIDEO_EXTENSIONS = {'.mp4', '.webm', '.mov', '.avi', '.mkv'}


def is_cloudinary_configured():
    if os.environ.get('CLOUDINARY_URL', '').strip():
        return True
    return all(
        os.environ.get(key, '').strip()
        for key in ('CLOUDINARY_CLOUD_NAME', 'CLOUDINARY_API_KEY', 'CLOUDINARY_API_SECRET')
    )


def configure_cloudinary():
    cloudinary_url = os.environ.get('CLOUDINARY_URL', '').strip()
    if cloudinary_url:
        cloudinary.config(cloudinary_url=cloudinary_url, secure=True)
        return True

    cloud_name = os.environ.get('CLOUDINARY_CLOUD_NAME', '').strip()
    api_key = os.environ.get('CLOUDINARY_API_KEY', '').strip()
    api_secret = os.environ.get('CLOUDINARY_API_SECRET', '').strip()
    if cloud_name and api_key and api_secret:
        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )
        return True
    return False


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Django 6+ FileField storage backend backed by Cloudinary.

    Keeps stored relative FieldFile names short (e.g. ``products/<uuid>.png``)
    so models with ``FileField(max_length=100)`` never overflow, while
    organizing assets under ``CLOUDINARY_FOLDER`` in Cloudinary.
    """

    def __init__(self, folder=None):
        self.base_folder = (
            folder if folder is not None else os.environ.get('CLOUDINARY_FOLDER', 'techbazaar')
        ).strip('/ ')

    @staticmethod
    def _normalize_name(name):
        return (name or '').replace('\\', '/').lstrip('/')

    @staticmethod
    def _resource_type_for_name(name):
        _, ext = posixpath.splitext(name.lower())
        if ext in IMAGE_EXTENSIONS:
            return 'image'
        if ext in VIDEO_EXTENSIONS:
            return 'video'
        return 'raw'

    def _public_id_and_format(self, name):
        clean_name = self._normalize_name(name)
        resource_type = self._resource_type_for_name(clean_name)
        prefixed = f'{self.base_folder}/{clean_name}' if self.base_folder else clean_name
        if resource_type == 'raw':
            return prefixed, '', resource_type
        stem, ext = posixpath.splitext(prefixed)
        return stem, ext.lstrip('.').lower(), resource_type

    def _save(self, name, content):
        configure_cloudinary()
        clean_name = self._normalize_name(name)
        dir_name = posixpath.dirname(clean_name)
        _, ext = posixpath.splitext(clean_name)
        short_filename = f'{uuid.uuid4().hex[:12]}{ext.lower()}'
        stored_name = f'{dir_name}/{short_filename}' if dir_name else short_filename

        public_id, _, resource_type = self._public_id_and_format(stored_name)
        if hasattr(content, 'seek'):
            content.seek(0)

        cloudinary.uploader.upload(
            content,
            public_id=public_id,
            resource_type=resource_type,
            overwrite=True,
            unique_filename=False,
        )
        return stored_name

    def _open(self, name, mode='rb'):
        asset_url = self.url(name)
        with urllib.request.urlopen(asset_url, timeout=30) as response:
            return ContentFile(response.read(), name=name)

    def delete(self, name):
        if not name:
            return
        configure_cloudinary()
        public_id, _, resource_type = self._public_id_and_format(name)
        try:
            cloudinary.uploader.destroy(public_id, resource_type=resource_type, invalidate=True)
        except Exception:
            pass

    def exists(self, name):
        # Stored names include a 12-char UUID token, avoiding extra Admin API calls on save.
        return False

    def size(self, name):
        configure_cloudinary()
        public_id, _, resource_type = self._public_id_and_format(name)
        try:
            info = cloudinary.api.resource(public_id, resource_type=resource_type)
            return int(info.get('bytes', 0))
        except Exception:
            return 0

    def url(self, name):
        configure_cloudinary()
        public_id, fmt, resource_type = self._public_id_and_format(name)
        options = {
            'resource_type': resource_type,
            'secure': True,
        }
        if fmt:
            options['format'] = fmt
        asset_url, _ = cloudinary.utils.cloudinary_url(public_id, **options)
        return asset_url
