from fastapi import FastAPI

from app.routers import images

app = FastAPI(
    title="Image Processing API",
    description="Resize, watermark and convert images with Pillow.",
    version="1.0.0",
)

app.include_router(images.router)