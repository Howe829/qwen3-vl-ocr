import os
import asyncio
from models import FoodProduct
from parser import Qwen3VLParser
from dotenv import load_dotenv
load_dotenv(".env")


async def main():
    parser = Qwen3VLParser(api_key=os.environ["DASHSCOPE_API_KEY"])
    # text = await parser.markdown("chocolate.png")
    # print(text)
    
    product = await parser.extract("chocolate.png", FoodProduct)
    print(product)


if __name__ == "__main__":
    asyncio.run(main())
