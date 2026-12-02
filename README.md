# Image Processing API

FastAPI + Pillow. Resize, watermark and convert images.

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | /images/resize | Resize an image or create a thumbnail |
| POST | /images/watermark | Add a text or logo watermark |
| POST | /images/convert | Convert format (jpeg / png / webp) |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Swagger UI: http://127.0.0.1:8000/docs

## Example requests

Use `curl.exe` on Windows PowerShell.

```bash
# Resize / thumbnail
curl -X POST "http://127.0.0.1:8000/images/resize?width=300&height=300&thumbnail=true" -F "file=@photo.jpg" -o thumb.jpg

# Text watermark
curl -X POST "http://127.0.0.1:8000/images/watermark?text=ITE%20ISTAD&position=bottom-right&opacity=0.6" -F "file=@photo.jpg" -o wm.jpg

# Convert to WebP
curl -X POST "http://127.0.0.1:8000/images/convert?format=webp&quality=80" -F "file=@photo.jpg" -o photo.webp
```

## Errors

| Code | Meaning |
|---|---|
| 400 | Invalid or empty image |
| 413 | File larger than 10 MB |
| 415 | Unsupported file type |
| 422 | Invalid parameters |