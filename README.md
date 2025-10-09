# Qwen3-VL OCR Parser
You can parse local image file with brand new qwen3-vl models.

# Features
- Parse image/pdf(local or url) to markdown.
- Extract named entities from the image.

# Install
```bash
uv add git+https://github.com/Howe829/qwen3-vl-ocr.git
```

# How to use
## Dashscope API
```bash
export DASHSCOPE_API_KEY=<YOUR_DASHSCOPE_API_KEY>
```
```python
import asyncio
import os
from qwen3_vl_ocr.parser import Qwen3VLParser

async def main():
    parser = Qwen3VLParser(api_key=os.environ["DASHSCOPE_API_KEY"])
    image_url = "https://raw.githubusercontent.com/QwenLM/Qwen3-VL/refs/heads/main/cookbooks/assets/ocr/ocr_example5.jpg"
    result = await parser.markdown(image_url)
    print(result)

if __name__=="__main__":
    asyncio.run(main())
```

## VLLM Server

```bash
export VLLM_BASE_URL=<YOUR_VLLM_SERVER_URL>
export VLLM_API_KEY=<YOUR_VLLM_API_KEY>
```
```python
import asyncio
import os
from qwen3_vl_ocr.parser import Qwen3VLParser

async def main():
    parser = Qwen3VLParser(
        base_url=os.environ["VLLM_BASE_URL"],
        api_key=os.environ["VLLM_API_KEY"],
        model="qwen3-vl",
    )
    image_url = "https://raw.githubusercontent.com/QwenLM/Qwen3-VL/refs/heads/main/cookbooks/assets/ocr/ocr_example5.jpg"
    result = await parser.markdown(image_url)
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
```

# Thanks

- [Qwen3-VL](https://github.com/QwenLM/Qwen3-VL) 
- [dots-ocr-client](https://github.com/sljeff/dots-ocr-client)