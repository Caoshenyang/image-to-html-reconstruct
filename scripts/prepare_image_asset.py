#!/usr/bin/env python3
"""Prepare image assets by removing a white or chroma-key background."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageOps


def parse_hex_color(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise argparse.ArgumentTypeError("Use a 6-digit hex color, for example #00ff00.")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def alpha_from_white(image: Image.Image, threshold: int, feather: float) -> Image.Image:
    rgb = image.convert("RGB")
    alpha = Image.new("L", rgb.size, 255)
    pixels = []
    for r, g, b in rgb.getdata():
        distance = 255 - min(r, g, b)
        if min(r, g, b) >= threshold:
            pixels.append(0)
        else:
            pixels.append(min(255, max(0, distance * 3)))
    alpha.putdata(pixels)
    if feather:
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    return alpha


def alpha_from_key(image: Image.Image, key: tuple[int, int, int], threshold: int, feather: float) -> Image.Image:
    rgb = image.convert("RGB")
    alpha = Image.new("L", rgb.size, 255)
    pixels = []
    kr, kg, kb = key
    for r, g, b in rgb.getdata():
        distance = ((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2) ** 0.5
        pixels.append(0 if distance <= threshold else 255)
    alpha.putdata(pixels)
    if feather:
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    return alpha


def despill_green(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    out = []
    for r, g, b, a in rgba.getdata():
        if a and g > r and g > b:
            g = int((r + b) / 2)
        out.append((r, g, b, a))
    rgba.putdata(out)
    return rgba


def crop_to_alpha(image: Image.Image) -> Image.Image:
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    return image.crop(bbox) if bbox else image


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--alpha", action="store_true", help="Remove near-white background.")
    parser.add_argument("--threshold", type=int, default=248)
    parser.add_argument("--key-color", type=parse_hex_color)
    parser.add_argument("--key-threshold", type=int, default=62)
    parser.add_argument("--feather", type=float, default=0)
    parser.add_argument("--despill", action="store_true")
    parser.add_argument("--padding", type=int, default=0)
    parser.add_argument("--no-crop", action="store_true")
    args = parser.parse_args()

    image = Image.open(args.input).convert("RGBA")
    if args.alpha:
        image.putalpha(alpha_from_white(image, args.threshold, args.feather))
    if args.key_color:
        image.putalpha(alpha_from_key(image, args.key_color, args.key_threshold, args.feather))
    if args.despill:
        image = despill_green(image)
    if not args.no_crop:
        image = crop_to_alpha(image)
    if args.padding:
        image = ImageOps.expand(image, border=args.padding, fill=(255, 255, 255, 0))

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
