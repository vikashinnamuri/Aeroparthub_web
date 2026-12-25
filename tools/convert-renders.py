"""Converts .build/renders/*.png to the WebP files the site serves (needs Pillow)."""
import glob
import os
from PIL import Image

os.makedirs("public/renders", exist_ok=True)
sizes = {"batteries": 1200, "still-battery": 900, "still-exploded": 1400, "still-drone": 1600}
for path in sorted(glob.glob(".build/renders/*.png")):
    name = os.path.splitext(os.path.basename(path))[0]
    if name in ("frames", "ground-shadow", "ground-shadow-raw"):
        continue
    im = Image.open(path)
    width = sizes.get(name, 640)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(f"public/renders/{name}.webp", quality=84, method=6)
    print(name, im.size, os.path.getsize(f"public/renders/{name}.webp") // 1024, "KB")

# link-preview image
base = Image.open(".build/renders/still-drone.png").convert("RGBA").resize((1200, 750), Image.LANCZOS)
card = Image.new("RGBA", (1200, 630), (244, 245, 249, 255))
card.alpha_composite(base, (0, 0), (0, 60))
logo = Image.open("public/brand/logo.webp").convert("RGBA")
logo.thumbnail((420, 100), Image.LANCZOS)
card.alpha_composite(logo, (48, 40))
card.convert("RGB").save("public/renders/social.jpg", quality=86)

# the aircraft's baked ground shadow, used by components/scene/Effects.tsx
Image.open(".build/renders/ground-shadow.png").save("public/renders/ground-shadow.webp", quality=85, method=6)
