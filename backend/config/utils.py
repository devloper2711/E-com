from PIL import Image, UnidentifiedImageError
from rest_framework import serializers


ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024


def validate_uploaded_image(uploaded_file, max_size=MAX_IMAGE_SIZE_BYTES):
    """Validate extension, byte size, and actual image payload via Pillow."""
    if not uploaded_file:
        return uploaded_file

    name = getattr(uploaded_file, 'name', '') or ''
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise serializers.ValidationError(
            f"Unsupported file format '.{ext}'. Allowed formats: {sorted(ALLOWED_IMAGE_EXTENSIONS)}"
        )

    if uploaded_file.size > max_size:
        raise serializers.ValidationError('File size exceeds limit of 5MB.')

    try:
        pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
        if hasattr(uploaded_file, 'seek'):
            uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img.verify()
        if hasattr(uploaded_file, 'seek'):
            uploaded_file.seek(pos)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise serializers.ValidationError('Uploaded file is not a valid image.') from exc

    return uploaded_file


def sanitize_csv_cell(value):
    """Neutralize spreadsheet formula injection characters in CSV exports."""
    if value is None:
        return ''
    text = str(value)
    if text and text[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text


def parse_bool(value, default=False):
    """Safely parse boolean flags from JSON or form-encoded payloads."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in ('true', '1', 'yes', 'on'):
        return True
    if s in ('false', '0', 'no', 'off', ''):
        return False
    return default


def parse_int(value, field_name='value', min_val=None):
    """Parse integer values safely, raising ValueError with a clear message."""
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid integer for {field_name}.") from exc
    if min_val is not None and parsed < min_val:
        raise ValueError(f"{field_name} must be at least {min_val}.")
    return parsed
