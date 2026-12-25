"""Cuts the industry slides out of real, CC0-licensed 360-degree photographs from Poly Haven.

    python tools/industry-photos.py        # needs numpy and Pillow; writes public/industries/*.webp

Nothing is generated or painted in: each slide is a straight perspective view of one photograph, with a light
colour grade. Licence and source of each are listed in docs/ASSETS.md.
"""
import json
import math
import os
import urllib.request

import numpy as np
from PIL import Image, ImageEnhance

# slide: (Poly Haven asset, heading as a fraction of the panorama, pitch degrees, horizontal field of view, exposure)
SLIDES = {
    "agriculture": ("citrus_orchard_road", 0.47, -3.0, 82, 1.04),
    "inspection": ("peppermint_powerplant", 0.215, 4.0, 82, 1.0),
    "robotics": ("machine_shop_02", 0.30, 5.0, 84, 1.04),
    "mapping": ("sunset_in_the_chalk_quarry", 0.80, 1.0, 82, 1.12),
    "research": ("aerodynamics_workshop", 0.155, 3.0, 80, 0.98),
    "logistics": ("industrial_pipe_and_valve_01", 0.425, 1.0, 84, 1.0),
}
W, H = 1600, 1000
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, ".build/sources/polyhaven")
OUT = os.path.join(ROOT, "public/industries")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "AssetFetcher/1.0"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def source(name):
    path = os.path.join(CACHE, f"{name}.jpg")
    if not os.path.exists(path):
        url = json.loads(get(f"https://api.polyhaven.com/files/{name}"))["tonemapped"]["url"]
        data = get(url)
        with open(path, "wb") as f:
            f.write(data)
    return path


def view(pano, heading, pitch, hfov):
    """Samples a pinhole camera view from an equirectangular image (bilinear)."""
    ph, pw, _ = pano.shape
    focal = (W / 2) / math.tan(math.radians(hfov) / 2)
    x, y = np.meshgrid(np.arange(W) - W / 2 + 0.5, np.arange(H) - H / 2 + 0.5)
    ray = np.stack([x, -y, np.full_like(x, focal)])
    ray /= np.linalg.norm(ray, axis=0)
    p = math.radians(pitch)
    up = ray[1] * math.cos(p) + ray[2] * math.sin(p)
    forward = ray[2] * math.cos(p) - ray[1] * math.sin(p)
    u = (np.arctan2(ray[0], forward) / (2 * math.pi) + heading) % 1.0 * pw - 0.5
    v = np.clip((0.5 - np.arcsin(np.clip(up, -1, 1)) / math.pi) * ph - 0.5, 0, ph - 1.001)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = (u - u0)[..., None], (v - v0)[..., None]
    a, b = pano[v0, u0 % pw], pano[v0, (u0 + 1) % pw]
    c, d = pano[v0 + 1, u0 % pw], pano[v0 + 1, (u0 + 1) % pw]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv


def main():
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for slide, (name, heading, pitch, hfov, exposure) in SLIDES.items():
        pano = np.asarray(Image.open(source(name)).convert("RGB"), np.float32)
        im = Image.fromarray(np.clip(view(pano, heading, pitch, hfov) + 0.5, 0, 255).astype(np.uint8))
        im = ImageEnhance.Brightness(im).enhance(exposure)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        out = os.path.join(OUT, f"{slide}.webp")
        for quality in (78, 70, 62, 54):          # stay inside the 220 KB per-image budget
            im.save(out, quality=quality, method=6)
            if os.path.getsize(out) <= 220_000:
                break
        print(slide, name, f"{os.path.getsize(out) // 1024} KB at quality {quality}")


if __name__ == "__main__":
    main()
