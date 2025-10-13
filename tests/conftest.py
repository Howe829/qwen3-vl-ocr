import os
import pytest
from dotenv import load_dotenv
from qwen3_vl_ocr.parser import Qwen3VLParser

load_dotenv(".env")


@pytest.fixture
def parser():
    return Qwen3VLParser(
        base_url=os.getenv("VLLM_BASE_URL"),
        api_key=os.getenv("VLLM_API_KEY"),
        model=os.getenv("VLLM_MODEL_NAME"),
    )
