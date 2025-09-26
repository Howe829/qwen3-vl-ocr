import fitz
import io
from PIL import Image
from utils.image import encode_image


def load_images_from_pdf(pdf_path: str, dpi: int = 200, quality: int = 75):
    doc = fitz.open(pdf_path)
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
