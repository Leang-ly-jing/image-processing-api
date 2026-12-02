import io
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError


class ImageProcessingError(Exception):
    print("Raised when an image cannot be read or processed.")


def open_image(data: bytes) -> tuple[Image.Image, str]:
    try:
        img = Image.open(io.BytesIO(data))
        fmt = img.format or "PNG"
        img.load()
        img = ImageOps.exif_transpose(img)  # fix phone-photo rotation
        return img, fmt
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ImageProcessingError("File is not a valid image")


def resize_image(img: Image.Image, width: int | None, height: int | None, thumbnail: bool) -> Image.Image:
    w0, h0 = img.size
    if width is None:
        width = max(1, round(w0 * height / h0))
    if height is None:
        height = max(1, round(h0 * width / w0))

    if thumbnail:
        out = img.copy()
        out.thumbnail((width, height), Image.Resampling.LANCZOS)  # keeps ratio, never upscales
        return out
    return img.resize((width, height), Image.Resampling.LANCZOS)


def _xy(base: tuple[int, int], wm: tuple[int, int], position: str, margin: int = 10) -> tuple[int, int]:
    W, H = base
    w, h = wm
    x = margin if "left" in position else W - w - margin if "right" in position else (W - w) // 2
    y = margin if "top" in position else H - h - margin if "bottom" in position else (H - h) // 2
    return max(0, x), max(0, y)


def add_text_watermark(img: Image.Image, text: str, position: str, opacity: float, font_size: int) -> Image.Image:
    base = img.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.load_default(size=font_size)

    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    x, y = _xy(base.size, (right - left, bottom - top), position)
    draw.text((x - left, y - top), text, font=font, fill=(255, 255, 255, int(255 * opacity)))
    return Image.alpha_composite(base, overlay)


def add_logo_watermark(img: Image.Image, logo_bytes: bytes, position: str, opacity: float) -> Image.Image:
    logo, _ = open_image(logo_bytes)
    base = img.convert("RGBA")
    logo = logo.convert("RGBA")

    new_w = max(1, base.width // 5)  # logo = 20% of image width
    new_h = max(1, round(logo.height * new_w / logo.width))
    logo = logo.resize((new_w, new_h), Image.Resampling.LANCZOS)
    logo.putalpha(logo.getchannel("A").point(lambda p: int(p * opacity)))

    base.alpha_composite(logo, dest=_xy(base.size, logo.size, position))
    return base


def encode_image(img: Image.Image, fmt: str, quality: int = 85) -> bytes:
    fmt = fmt.upper()
    if fmt == "JPEG" and img.mode != "RGB":  # JPEG has no transparency
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, "white")
        bg.paste(rgba, mask=rgba.getchannel("A"))
        img = bg
    buf = io.BytesIO()
    try:
        img.save(buf, format=fmt, quality=quality)
    except (OSError, KeyError, ValueError):
        raise ImageProcessingError(f"Cannot save image as {fmt}")
    return buf.getvalue()