#!/usr/bin/env python3
"""Compare a reference mockup with a browser screenshot."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageStat


def parse_clip(value: str) -> tuple[str, tuple[int, int, int, int]]:
    name, raw_box = value.split(":", 1)
    x, y, w, h = [int(part.strip()) for part in raw_box.split(",")]
    return name, (x, y, x + w, y + h)


def metrics(reference: Image.Image, candidate: Image.Image) -> dict[str, float]:
    diff = ImageChops.difference(reference, candidate)
    stat = ImageStat.Stat(diff)
    channel_means = stat.mean
    mae = sum(channel_means) / len(channel_means)
    squared = sum(value * value for value in stat.rms) / len(stat.rms)
    rmse = math.sqrt(squared)
    max_delta = max(stat.extrema[channel][1] for channel in range(len(stat.extrema)))
    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "max_delta": float(max_delta),
        "normalized_mae": round(mae / 255, 6),
    }


def save_outputs(reference: Image.Image, candidate: Image.Image, out_dir: Path, prefix: str) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    diff = ImageChops.difference(reference, candidate)
    heatmap = diff.convert("L")
    heatmap = ImageEnhance.Contrast(heatmap).enhance(4)
    heatmap = ImageEnhance.Brightness(heatmap).enhance(2)

    diff_path = out_dir / f"{prefix}-diff.png"
    heatmap_path = out_dir / f"{prefix}-heatmap.png"
    diff.save(diff_path)
    heatmap.save(heatmap_path)

    result = metrics(reference, candidate)
    result.update({"diff": str(diff_path), "heatmap": str(heatmap_path)})
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="mockup")
    parser.add_argument("--clip", action="append", default=[], help="name:x,y,w,h")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    reference = Image.open(args.reference).convert("RGB")
    candidate = Image.open(args.candidate).convert("RGB")
    original_candidate_size = candidate.size
    if candidate.size != reference.size:
        candidate = candidate.resize(reference.size, Image.Resampling.LANCZOS)

    report: dict[str, object] = {
        "reference_size": reference.size,
        "candidate_size": original_candidate_size,
        "candidate_resized_to_reference": original_candidate_size != reference.size,
        "overall": save_outputs(reference, candidate, out_dir, args.prefix),
        "clips": {},
    }

    for clip in args.clip:
        name, box = parse_clip(clip)
        ref_clip = reference.crop(box)
        cand_clip = candidate.crop(box)
        report["clips"][name] = save_outputs(ref_clip, cand_clip, out_dir, f"{args.prefix}-{name}")

    metrics_path = out_dir / f"{args.prefix}-metrics.json"
    metrics_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
