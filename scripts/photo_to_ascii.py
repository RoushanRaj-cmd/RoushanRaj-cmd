"""Convert any portrait photo into pure monospace ASCII symbols for a cowsay terminal header."""

import argparse
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

RAMP = " .:-=+*#%@"


def image_to_ascii(image_path: Path, width: int = 66, invert: bool = False, threshold: int = 24) -> str:
    img = Image.open(image_path).convert("L")
    if invert:
        img = ImageOps.invert(img)
    img = ImageEnhance.Contrast(img).enhance(1.25)

    w, h = img.size
    height = max(1, int(width * (h / w) * 0.46))
    resized = img.resize((width, height), Image.Resampling.LANCZOS)

    data = list(resized.getdata())
    lo = min(data) + threshold
    hi = max(data)

    lines = []
    for row in range(height):
        chars = []
        for col in range(width):
            val = resized.getpixel((col, row))
            if val <= lo:
                chars.append(" ")
            else:
                norm = min(1.0, max(0.0, (val - lo) / max(1, hi - lo)))
                chars.append(RAMP[int(norm * (len(RAMP) - 1))])
        lines.append("".join(chars).rstrip())

    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate pure-text ASCII art from a portrait photo.")
    parser.add_argument("image", type=Path, help="Input image path")
    parser.add_argument("--width", type=int, default=66, help="Output width in characters")
    parser.add_argument("--invert", action="store_true", help="Invert brightness for light backgrounds")
    parser.add_argument("--threshold", type=int, default=24, help="Background cutoff threshold")
    args = parser.parse_args()
    print(image_to_ascii(args.image, width=args.width, invert=args.invert, threshold=args.threshold))
