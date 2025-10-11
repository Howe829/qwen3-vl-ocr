import pytest
import httpx
from io import BytesIO

def download_file(file_url: str) -> BytesIO:
    response = httpx.get(file_url)
    if response.status_code == 200:
        buffer = BytesIO()
        buffer.write(response.content)
        print(response.headers)
        return buffer
    raise ValueError(f"{file_url} download failed, {response.status_code}")

# @pytest.mark.asyncio
# async def test_image_to_markdown(parser):
#     image_url = (
#         "https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3-VL/qwen3vl_arc.jpg"
#     )
#     result = await parser.markdown(image_url)
#     assert len(result) != 0


# @pytest.mark.asyncio
# async def test_pdf_to_markdown(parser):
#     pdf_url = "https://arxiv.org/pdf/2502.13923"
#     result = await parser.parse_pdf(pdf_url)
#     assert len(result) != 0


def test_download_file():
    file_content = download_file("https://ls-pub.oss-cn-beijing.aliyuncs.com/ocr_example5.jpg")