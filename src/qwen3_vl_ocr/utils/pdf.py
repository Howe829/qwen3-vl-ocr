import io
import fitz
import httpx
from PIL import Image
from pathlib import Path
from typing import Union
from io import BytesIO
from qwen3_vl_ocr.utils.image import encode_image


def download_pdf(pdf_url: str) -> BytesIO:
    response = httpx.get(pdf_url)
    if response.status_code == 200:
        return BytesIO(response.content)
    raise ValueError(f"{pdf_url} download failed, {response.status_code}")


def open_document(source: Union[str, Path, bytes, BytesIO]) -> fitz.Document:
    if isinstance(source, (str, Path)):
        # Path
        path = str(source)
        if path.startswith("http"):
            return fitz.open(stream=download_pdf(path))
        return fitz.open(path)
    elif isinstance(source, bytes):
        # bytes
        return fitz.open(stream=BytesIO(source), filetype="pdf")
    elif isinstance(source, BytesIO):
        # BytesIO
        return fitz.open(stream=source, filetype="pdf")
    else:
        raise TypeError("source must be str, Path, bytes or BytesIO")


def load_images_from_pdf(
    source: Union[str, Path, bytes, BytesIO], dpi: int = 200, quality: int = 75
) -> list[str]:
    doc = open_document(source)
    images = []
    for page in doc:
        pix = page.get_pixmap(dpi=dpi)
        mode = "RGBA" if pix.alpha else "RGB"
        img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality)
        b64_data = encode_image(image_bytes=buffer.getvalue(), mime_type="image/jpeg")
        images.append(b64_data)

    return images
