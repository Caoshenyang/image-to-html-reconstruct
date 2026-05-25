#!/usr/bin/env python3
"""Crop named regions from an image."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image


SAFE_NAME = re.compile(r"[^a-zA-Z0-9._-]+")


def parse_region(value: str) -> dict[str, object]:
    name, raw_box = value.split(":", 1)
    x, y, w, h = [int(part.strip()) for part in raw_box.split(",")]
    return {"name": name, "box": [x, y, w, h]}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--regions-json", help="JSON file with [{name, box:[x,y,w,h]}]")
    parser.add_argument("--region", action="append", default=[], help="name:x,y,w,h")
    args = parser.parse_args()

    regions: list[dict[str, object]] = []
    if args.regions_json:
        regions.extend(json.loads(Path(args.regions_json).read_text(encoding="utf-8")))
    regions.extend(parse_region(region) for region in args.region)

    if not regions:
        raise SystemExit("No regions provided.")

    image = Image.open(args.image)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for region in regions:
        name = SAFE_NAME.sub("-", str(region["name"]).strip()).strip("-") or "region"
        x, y, w, h = [int(v) for v in region["box"]]
        crop = image.crop((x, y, x + w, y + h))
        path = out_dir / f"{name}.png"
        crop.save(path)
        print(path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
