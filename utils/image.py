import base64
import magic
from pathlib import Path

m = magic.Magic(mime=True)


def read_image(image_path: Path) -> str:
    with image_path.open("rb") as image_file:
        buffer = image_file.read()
        return encode_image(buffer, m.from_buffer(buffer))


def encode_image(image_bytes: bytes, mime_type: str) -> str:
    base64_image = base64.b64encode(image_bytes).decode("utf8")
    return f"data:{mime_type};base64,{base64_image}"
