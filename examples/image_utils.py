"""Load captcha images from a file, URL or data URI, and build a demo image (unit-tested)."""
from __future__ import annotations

import base64
import io
import os
import random

MAX_BYTES = 50_000  # the ImageToText API rejects bigger images


def load_image(source: str, fetch=None) -> bytes:
    """Accepts a local path, an http(s) URL or a `data:image/...;base64,` string."""
    if source.startswith("data:image"):
        return base64.b64decode(source.split(",", 1)[1])
    if source.startswith(("http://", "https://")):
        if fetch is None:
            import requests
            fetch = lambda url: requests.get(url, timeout=30).content  # noqa: E731
        return fetch(source)
    with open(source, "rb") as fh:
        return fh.read()


def check_size(data: bytes) -> bytes:
    if len(data) < 100:
        raise ValueError("Image is smaller than 100 bytes: probably an empty or broken file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"Image is {len(data)} bytes; crop or recompress it below {MAX_BYTES} bytes")
    return data


def make_demo_captcha(text: str = "K7M3Q", seed: int = 7) -> bytes:
    """Draw a simple distorted text captcha with Pillow so the example runs without any website."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    rnd = random.Random(seed)
    img = Image.new("RGB", (200, 70), (240, 240, 240))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=40)
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()
    for i, ch in enumerate(text):
        draw.text((15 + i * 36, 10 + rnd.randint(-6, 6)), ch, fill=(rnd.randint(0, 90),) * 3, font=font)
    for _ in range(6):
        draw.line([(rnd.randint(0, 200), rnd.randint(0, 70)), (rnd.randint(0, 200), rnd.randint(0, 70))],
                  fill=(120, 120, 120), width=1)
    buf = io.BytesIO()
    img.filter(ImageFilter.SMOOTH).save(buf, format="PNG")
    return buf.getvalue()


def require_api_key(env: dict | None = None) -> str:
    key = ((os.environ if env is None else env).get("CAPMONSTER_API_KEY") or "").strip()
    if not key:
        raise SystemExit("CAPMONSTER_API_KEY is not set. Export it first, e.g. export CAPMONSTER_API_KEY=your_key")
    return key
