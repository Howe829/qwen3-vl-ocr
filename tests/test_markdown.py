import pytest

@pytest.mark.asyncio
async def test_image_to_markdown(parser):
    image_url = (
        "https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3-VL/qwen3vl_arc.jpg"
    )
    result = await parser.markdown(image_url)
    assert len(result) != 0


@pytest.mark.asyncio
async def test_pdf_to_markdown(parser):
    pdf_url = "https://arxiv.org/pdf/2502.13923"
    result = await parser.markdown(pdf_url)
    assert len(result) != 0