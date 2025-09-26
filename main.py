import os
import time
import asyncio
from models import FoodProduct
from parser import Qwen3VLParser
from dotenv import load_dotenv
from utils.pdf import load_images_from_pdf

load_dotenv(".env")


async def main():
    parser = Qwen3VLParser(api_key=os.environ["DASHSCOPE_API_KEY"])
    # # text = await parser.markdown("chocolate.png")
    # # print(text)

    # product = await parser.extract("chocolate.png", FoodProduct)
    # print(product)
    start = time.perf_counter()
    text = await parser.parse_pdf("test.pdf")
    end = time.perf_counter()
    print(f"Elapsed: {end-start:.2f}")
    with open("test.md", "w") as f:
        f.write(text)


if __name__ == "__main__":
    asyncio.run(main())
