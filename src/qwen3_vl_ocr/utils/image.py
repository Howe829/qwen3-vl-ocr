import base64
import magic
from pathlib import Path
from typing import Union
from io import BytesIO

m = magic.Magic(mime=True)


def read_image(source: Union[str, Path, bytes, BytesIO]) -> str:
    if isinstance(source, Path):
        with source.open("rb") as image_file:
            buffer = image_file.read()
            return encode_image(buffer, m.from_buffer(buffer))
    elif isinstance(source, str):
        if source.startswith("http"):
            return source
        with open(source, 'rb') as image_file:
            buffer = image_file.read()
            return encode_image(buffer, m.from_buffer(buffer))
    elif isinstance(source, bytes):
        return encode_image(source, m.from_buffer(source))
        
    elif isinstance(source, BytesIO):
        image_content = source.read()
        return encode_image(image_content, m.from_buffer(image_content))
    else:
        ValueError("Unsupported source type")


def encode_image(image_bytes: bytes, mime_type: str) -> str:
    base64_image = base64.b64encode(image_bytes).decode("utf8")
    return f"data:{mime_type};base64,{base64_image}"
