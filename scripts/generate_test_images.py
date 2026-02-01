#!/usr/bin/env python3
"""Generate test images for Bruno collection and manual testing."""

from pathlib import Path

from PIL import Image, ImageDraw


def make_face(hair_color, bg=(210, 180, 160)):
    img = Image.new("RGB", (256, 256), color=bg)
    draw = ImageDraw.Draw(img)
    draw.ellipse([48, 28, 208, 228], fill=(220, 190, 170))
    draw.ellipse([80, 90, 110, 115], fill=(60, 40, 30))
    draw.ellipse([146, 90, 176, 115], fill=(60, 40, 30))
    draw.ellipse([113, 130, 143, 165], fill=(200, 170, 150))
    draw.arc([95, 160, 161, 195], start=0, end=180, fill=(150, 80, 80), width=2)
    draw.chord([48, 10, 208, 100], start=180, end=0, fill=hair_color)
    return img


def main():
    out = Path(__file__).resolve().parent.parent / "bruno" / "test_images"
    out.mkdir(parents=True, exist_ok=True)

    make_face((30, 20, 15)).save(out / "face.png")
    make_face((220, 190, 100)).save(out / "shape.png")
    make_face((180, 40, 30)).save(out / "color.png")

    print(f"Test images written to {out}")


if __name__ == "__main__":
    main()
