from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile, status

from app.schemas.image import ConvertParams, ErrorResponse, ResizeParams, WatermarkParams
from app.services import image_service as svc

router = APIRouter(prefix="/images", tags=["Images"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_BYTES = 10 * 1024 * 1024  # 10 MB



IMAGE_RESPONSES = {
    200: {"content": {"image/jpeg": {}, "image/png": {}, "image/webp": {}}, "description": "Processed image"},
    400: {"model": ErrorResponse},
    413: {"model": ErrorResponse},
    415: {"model": ErrorResponse},
}


async def read_upload(file: UploadFile) -> bytes:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Only JPEG, PNG, WEBP allowed")
    data = await file.read()
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Empty file")
    if len(data) > MAX_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "File exceeds 10 MB")
    return data


def image_response(data: bytes, fmt: str, name: str, extra: dict | None = None) -> Response:
    fmt = fmt.lower()
    headers = {"Content-Disposition": f'inline; filename="{name}.{fmt}"', **(extra or {})}
    return Response(content=data, media_type=f"image/{fmt}", headers=headers)

#End point For Resize
@router.post("/resize", response_class=Response, responses=IMAGE_RESPONSES,
             summary="Resize an image or create a thumbnail")
async def resize(file: Annotated[UploadFile, File()], params: Annotated[ResizeParams, Query()]):
    data = await read_upload(file)
    try:
        img, fmt = svc.open_image(data)
        out = svc.resize_image(img, params.width, params.height, params.thumbnail)
        result = svc.encode_image(out, fmt)
    except svc.ImageProcessingError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    return image_response(result, fmt, "resized",
                          {"X-Image-Width": str(out.width), "X-Image-Height": str(out.height)})

#Endpoint For watermark
@router.post("/watermark", response_class=Response, responses=IMAGE_RESPONSES,
             summary="Add a text or logo watermark")
async def watermark(
    file: Annotated[UploadFile, File()],
    params: Annotated[WatermarkParams, Query()],
    logo: Annotated[UploadFile | None, File()] = None,
):
    if not params.text and logo is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Provide 'text' or a 'logo' file")
    data = await read_upload(file)
    try:
        img, fmt = svc.open_image(data)
        if logo is not None:
            out = svc.add_logo_watermark(img, await read_upload(logo), params.position.value, params.opacity)
        else:
            out = svc.add_text_watermark(img, params.text, params.position.value,
                                         params.opacity, params.font_size)
        result = svc.encode_image(out, fmt)
    except svc.ImageProcessingError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    return image_response(result, fmt, "watermarked")

#Endpoint for covert
@router.post("/convert", response_class=Response, responses=IMAGE_RESPONSES,
             summary="Convert image format (jpeg / png / webp)")
async def convert(file: Annotated[UploadFile, File()], params: Annotated[ConvertParams, Query()]):
    data = await read_upload(file)
    try:
        img, _ = svc.open_image(data)
        result = svc.encode_image(img, params.format.value, params.quality)
    except svc.ImageProcessingError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    return image_response(result, params.format.value, "converted")