import os
import re
import json
import asyncio
from io import BytesIO
from openai import AsyncOpenAI
from pathlib import Path
from pydantic import BaseModel
from typing import Literal
from qwen3_vl_ocr.prompts import PROMPTS
from qwen3_vl_ocr.utils.image import read_image
from qwen3_vl_ocr.utils.pdf import load_images_from_pdf
from typing import get_args, get_origin, List, Union, Type


class Qwen3VLParser:
    """
    parse image or pdf file with Qwen3-VL
    """

    def __init__(
        self,
        api_key: str = None,
        base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1",
        model: str = "qwen3-vl-plus",
        concurrency: int = 10,
    ):
        if api_key is None:
            api_key = os.getenv("DASHSCOPE_API_KEY")
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.sem = asyncio.Semaphore(concurrency)

    def _get_prompt(
        self,
        parse_mode: Literal["markdown", "layout_2d", "structured"],
        structured_model: Type[BaseModel] = None,
    ):
        prompt = PROMPTS[parse_mode]
        if parse_mode == "structured":
            prompt = prompt.format(self._get_field_instructions(structured_model))
        return prompt

    def _annotation_to_str(self, annotation) -> str:
        origin = get_origin(annotation)
        args = get_args(annotation)
        if origin is None:
            return annotation.__name__
        elif origin is list or origin is List:
            return f"List[{self._annotation_to_str(args[0])}]"
        elif origin is Union:
            if len(args) == 2 and type(None) in args:
                non_none = args[0] if args[1] is type(None) else args[1]
                return f"Optional[{self._annotation_to_str(non_none)}]"
            else:
                inner = ", ".join(self._annotation_to_str(a) for a in args)
                return f"Union[{inner}]"
        else:
            return str(annotation)

    def _get_field_instructions(self, structured_model: Type[BaseModel]):
        field_instructions = ""
        for field_name, field_info in structured_model.model_fields.items():
            field_instructions += f"{field_name}({self._annotation_to_str(field_info.annotation)}): {field_info.description}\n"
        return field_instructions

    async def _inference(
        self,
        image_url: str,
        prompt: str,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
        response_format: dict | None = None,
    ):
        """
        inference with model
        Args:
            image_url(str): image url or base64 data
        """

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "min_pixels": min_pixels,
                        "max_pixels": max_pixels,
                        "image_url": {"url": image_url},
                    },
                ],
            }
        ]

        completion = await self.client.chat.completions.create(
            model=self.model, messages=messages, response_format=response_format
        )
        return completion.choices[0].message.content


    async def markdown(
        self,
        source: Union[str, Path, bytes, BytesIO],
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
    ) -> str:
        prompt = self._get_prompt("markdown")
        return await self._inference(
            image_url=read_image(source),
            prompt=prompt,
            min_pixels=min_pixels,
            max_pixels=max_pixels,
        )

    async def extract(
        self,
        source: Union[str, Path, bytes, BytesIO],
        structured_model: BaseModel,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
    ) -> BaseModel:
        prompt = self._get_prompt("structured", structured_model=structured_model)
        content = await self._inference(
            image_url=self.get_image(image),
            prompt=prompt,
            min_pixels=min_pixels,
            max_pixels=max_pixels,
        )
        return self._format_structured_result(content, structured_model)

    async def parse_image(
        self,
        image: str,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
    ) -> str:
        prompt = self._get_prompt("markdown")
        return await self._inference(
            image_url=self.get_image(image),
            prompt=prompt,
            min_pixels=min_pixels,
            max_pixels=max_pixels,
        )

    async def extract_image(
        self,
        image: str,
        structured_model: BaseModel,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
    ) -> BaseModel:
        prompt = self._get_prompt("structured", structured_model=structured_model)
        content = await self._inference(
            image_url=self.get_image(image),
            prompt=prompt,
            min_pixels=min_pixels,
            max_pixels=max_pixels,
        )
        return self._format_structured_result(content, structured_model)

    def _format_structured_result(self, result: str, structured_model: Type[BaseModel]):
        try:
            return structured_model(**json.loads(result))
        except json.decoder.JSONDecodeError:
            pattern = r"\{.*?\}"
            match, *_ = re.findall(pattern, result, re.DOTALL)
            return structured_model(**json.loads(match))

    async def _bounded_inference(
        self,
        image_url: str,
        prompt: str,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
        response_format: dict | None = None,
    ):
        async with self.sem:
            return await self._inference(
                image_url=image_url,
                prompt=prompt,
                min_pixels=min_pixels,
                max_pixels=max_pixels,
                response_format=response_format,
            )

    async def _batch_inference(
        self,
        image_urls: list[str],
        prompt: str,
        min_pixels: int = 512 * 32 * 32,
        max_pixels: int = 2048 * 32 * 32,
        response_format: dict | None = None,
    ):
        """
        inference with model
        Args:
            image_url(str): image url or base64 data
        """
        content = [
            {"type": "text", "text": prompt},
        ]

        for image_url in image_urls:
            content.append(
                {
                    "type": "image_url",
                    "min_pixels": min_pixels,
                    "max_pixels": max_pixels,
                    "image_url": {"url": image_url},
                }
            )

        messages = [
            {
                "role": "user",
                "content": content,
            }
        ]

        completion = await self.client.chat.completions.create(
            model=self.model, messages=messages, response_format=response_format
        )
        return completion.choices[0].message.content

    async def parse_pdf(
        self, source: Union[str, Path, bytes, BytesIO], batch_infer: bool = False
    ) -> str:
        images = load_images_from_pdf(source)
        prompt = self._get_prompt("markdown")
        if batch_infer:
            return await self._batch_inference(image_urls=images, prompt=prompt)

        tasks = [self._bounded_inference(image, prompt) for image in images]
        results = await asyncio.gather(*tasks)
        return "\n".join(results)

    async def extract_pdf(
        self,
        source: Union[str, Path, bytes, BytesIO],
        structured_model: BaseModel,
    ) -> str:
        images = load_images_from_pdf(source)
        prompt = self._get_prompt("structured", structured_model=structured_model)
        content = await self._batch_inference(
            image_urls=images, prompt=prompt
        )
        return self._format_structured_result(content, structured_model)
