import pytest
from pydantic import BaseModel
from pydantic import BaseModel, Field
from typing import List, Optional


class FoodProduct(BaseModel):
    name: str = Field(..., description="品名")
    product_type: str = Field(..., description="产品类型")
    shelf_life: str = Field(..., description="保质期")
    ingredients: List[str] = Field(..., description="配料列表")
    standard_code: str = Field(..., description="产品标准代号")
    storage: str = Field(..., description="贮存条件")
    license_number: str = Field(..., description="食品生产许可证编号")
    manufacture_date: Optional[str] = Field(
        None, description="生产日期 format: YYYY-mm-DD"
    )
    manufacturer: str = Field(..., description="制造商名称")
    address: str = Field(..., description="生产地址")
    phone: str = Field(..., description="联系电话")
    fax: Optional[str] = Field(None, description="传真号码")
    origin: str = Field(..., description="产地")


@pytest.mark.asyncio
async def test_extract_image(parser):
    print(FoodProduct.__name__)
    image_url = "https://ls-pub.oss-cn-beijing.aliyuncs.com/ocr_example5.jpg"
    result = await parser.extract(image_url, FoodProduct)
    assert len(result.name) != 0
