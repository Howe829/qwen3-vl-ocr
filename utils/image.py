import base64
import magic
from pathlib import Path

m = magic.Magic(mime=True)


def encode_image(image_path: Path) -> str:
    with image_path.open("rb") as image_file:
        buffer = image_file.read()
        base64_image = base64.b64encode(buffer).decode("utf8")
        return f"data:{m.from_buffer(buffer)};base64,{base64_image}"
