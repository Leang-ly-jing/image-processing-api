from enum import Enum
from pydantic import BaseModel, Field, model_validator

#Model for validate image format
class ImageFormat(str, Enum):
    jpeg = "jpeg"
    png = "png"
    webp = "webp"

#For validate position
class Position(str, Enum):
    top_left = "top-left"
    top_right = "top-right"
    bottom_left = "bottom-left"
    bottom_right = "bottom-right"
    center = "center"

#Param for resize image
class ResizeParams(BaseModel):
    width: int | None = Field(None, ge=1, le=5000)
    height: int | None = Field(None, ge=1, le=5000)
    thumbnail: bool = False

    @model_validator(mode="after")
    def need_width_or_height(self):
        if self.width is None and self.height is None:
            raise ValueError("Provide at least width or height")
        return self

#param for set watermark
class WatermarkParams(BaseModel):
    text: str | None = Field(None, min_length=1, max_length=100)
    position: Position = Position.bottom_right
    opacity: float = Field(0.5, ge=0.1, le=1.0)
    font_size: int = Field(36, ge=8, le=200)


class ConvertParams(BaseModel):
    format: ImageFormat
    quality: int = Field(85, ge=1, le=100)


class ErrorResponse(BaseModel):
    detail: str