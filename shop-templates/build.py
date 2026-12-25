"""Validate resources/ and package a clean static dist/ folder ready for any host."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESOURCES = ROOT / "resources"
THEMES = ROOT / "themes"
DIST = ROOT / "dist"


def validate() -> list[str]:
    errors: list[str] = []
    shop_path = RESOURCES / "shop.json"
    items_path = RESOURCES / "items.json"

    if not shop_path.exists():
        return ["Missing resources/shop.json"]
    if not items_path.exists():
        return ["Missing resources/items.json"]

    shop = json.loads(shop_path.read_text(encoding="utf-8"))
    items = json.loads(items_path.read_text(encoding="utf-8"))

    if not shop.get("name"):
        errors.append("shop.json: 'name' is required.")

    default_theme = shop.get("defaultTheme", "atelier-minimal")
    if not (THEMES / f"{default_theme}.css").exists():
        available = sorted(p.stem for p in THEMES.glob("*.css"))
        errors.append(
            f"shop.json: unknown defaultTheme '{default_theme}'. Available: {', '.join(available)}"
        )

    logo = shop.get("logo")
    if logo and not (ROOT / logo).exists():
        errors.append(f"shop.json: logo file not found at '{logo}'.")

    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        item_id = item.get("id")
        if not item_id:
            errors.append(f"items.json[{idx}]: missing 'id'.")
        elif item_id in seen_ids:
            errors.append(f"items.json[{idx}]: duplicate id '{item_id}'.")
        seen_ids.add(str(item_id))

        if not item.get("name"):
            errors.append(f"items.json[{idx}]: missing 'name'.")
        if not isinstance(item.get("price"), (int, float)) or item["price"] < 0:
            errors.append(f"items.json[{idx}]: 'price' must be a non-negative number.")

        img = item.get("image")
        if img and not (ROOT / img).exists():
            errors.append(f"items.json[{idx}]: image not found at '{img}'.")

    return errors


def build() -> None:
    errors = validate()
    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        raise SystemExit(1)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    for filename in ("index.html", "base.css", "app.js"):
        shutil.copy2(ROOT / filename, DIST / filename)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copytree(THEMES, DIST / "themes")
    shutil.copytree(RESOURCES, DIST / "resources")

    print(f"Validated resources/ and built deployable static site in: {DIST}")


if __name__ == "__main__":
    build()
