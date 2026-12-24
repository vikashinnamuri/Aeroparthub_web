"""Cuts the logo out of the supplied reference image. Usage: python make_logo.py <reference.png>
Writes public/brand/logo.webp (for light backgrounds) and logo-light.webp (for navy)."""
import sys
from PIL import Image

src = Image.open(sys.argv[1]).convert("RGB").crop((68, 14, 398, 89))
src = src.resize((src.width * 3, src.height * 3), Image.LANCZOS)
dark, light = Image.new("RGBA", src.size), Image.new("RGBA", src.size)
for y in range(src.height):
    for x in range(src.width):
        r, g, b = src.getpixel((x, y))
        # white background -> alpha, then un-blend the colour from white
        a = max(255 - r, 255 - g, 255 - b) / 255
        a = 0.0 if a < 0.07 else min(1.0, a * 1.12)
        if a == 0:
            continue
        c = tuple(max(0, min(255, round((v - 255 * (1 - a)) / a))) for v in (r, g, b))
        dark.putpixel((x, y), (*c, round(a * 255)))
        if c[0] > c[2] * 1.3:          # orange stays
            lc = c
        elif c[2] > 170:               # electric blue lifts
            lc = (127, 176, 255)
        else:                          # navy and black become white
            lc = (255, 255, 255)
        light.putpixel((x, y), (*lc, round(a * 255)))
dark.save("public/brand/logo.webp", quality=95)
light.save("public/brand/logo-light.webp", quality=95)
print(dark.size)
