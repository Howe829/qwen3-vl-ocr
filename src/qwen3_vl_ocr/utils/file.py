
import base64
import fitz
import httpx
import magic
from io import BytesIO
from urllib import parse
from PIL import Image

indicator = magic.Magic(mime=True)

class FileUtils:
        
    @staticmethod
    def encode_image(image_bytes: bytes, mime_type: str) -> str:
        base64_image = base64.b64encode(image_bytes).decode("utf8")
        return f"data:{mime_type};base64,{base64_image}"
    
    @classmethod
    def read_image(cls, source: str) -> str:
        if source.startswith("http"):
            return source
        with open(source, 'rb') as image_file:
            buffer = image_file.read()
            return cls.encode_image(buffer, indicator.from_buffer(buffer))
    
    @staticmethod
    def is_online(source: str) -> bool:
        result = parse.urlparse(source)
        return result.scheme != ""

    @staticmethod
    def head_file(file_url: str) -> str:
        response = httpx.head(file_url)
        if response.status_code == 200:
            return response.headers.get("content-type")
    @classmethod
    def is_pdf(cls, source: str)->bool:
        if cls.is_online(source):
            return cls.head_file(source) == "application/pdf"
        return indicator.from_file(source) == "application/pdf"
        
    @staticmethod
    def download_file(pdf_url: str) -> BytesIO:
        response = httpx.get(pdf_url)
        if response.status_code == 200:
            return BytesIO(response.content)
        raise ValueError(f"{pdf_url} download failed, {response.status_code}")
    
    @classmethod
    def read_pdf(cls, source: str) -> fitz.Document:
        if cls.is_online(source):
            return fitz.open(stream=cls.download_file(source))
        return fitz.open(source)
    
    @classmethod
    def load_images_from_pdf(
        cls, source: str, dpi: int = 200, quality: int = 75
    ) -> list[str]:
        doc = cls.read_pdf(source)
        images = []
        for page in doc:
            pix = page.get_pixmap(dpi=dpi)
            mode = "RGBA" if pix.alpha else "RGB"
            img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
            buffer = BytesIO()
            img.save(buffer, format="JPEG", quality=quality)
            b64_data = cls.encode_image(image_bytes=buffer.getvalue(), mime_type="image/jpeg")
            images.append(b64_data)
    
        return images