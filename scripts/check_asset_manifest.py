#!/usr/bin/env python3
"""Check that reconstruction HTML/CSS does not use raw reference crops."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, help="Directory containing index.html, styles.css, and asset-manifest.json.")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    manifest_path = output_dir / "asset-manifest.json"
    html = read_text(output_dir / "index.html")
    css = read_text(output_dir / "styles.css")
    combined = html + "\n" + css

    errors: list[str] = []
    if "assets/reference/" in combined or "assets\\reference\\" in combined:
        errors.append("HTML/CSS references assets/reference/* raw crops.")

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for item in manifest:
            name = item.get("name", "<unnamed>")
            final_asset = item.get("finalAsset")
            status = item.get("status")
            allowed = item.get("allowedInHtml", False)
            if status == "needs-remake" and final_asset and final_asset in combined:
                errors.append(f"{name}: needs-remake asset is referenced by HTML/CSS: {final_asset}")
            if status not in {
                "generated",
                "cleaned",
                "vectorized",
                "approved-raw",
                "needs-remake",
                "requires-native-alpha",
                "blocked-by-tooling",
                "accepted-approximation",
            }:
                errors.append(f"{name}: unknown status {status!r}")
            if status in {
                "generated",
                "cleaned",
                "vectorized",
                "approved-raw",
                "accepted-approximation",
            } and not allowed:
                errors.append(f"{name}: status is {status} but allowedInHtml is not true.")
    else:
        errors.append("asset-manifest.json is missing.")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Asset manifest check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
