"""Validate resources/, build dist/, and package 100 individual ZIP downloads + full pack."""

from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESOURCES = ROOT / "resources"
THEMES = ROOT / "themes"
DIST = ROOT / "dist"


def validate() -> tuple[list[str], dict, list[dict], list[dict]]:
    errors: list[str] = []
    shop_path = RESOURCES / "shop.json"
    items_path = RESOURCES / "items.json"
    themes_path = RESOURCES / "themes.json"

    if not shop_path.exists():
        return ["Missing resources/shop.json"], {}, [], []
    if not items_path.exists():
        return ["Missing resources/items.json"], {}, [], []
    if not themes_path.exists():
        return ["Missing resources/themes.json (run generate_themes.py)"], {}, [], []

    shop = json.loads(shop_path.read_text(encoding="utf-8"))
    items = json.loads(items_path.read_text(encoding="utf-8"))
    themes = json.loads(themes_path.read_text(encoding="utf-8"))

    if not shop.get("name"):
        errors.append("shop.json: 'name' is required.")

    default_theme = shop.get("defaultTheme", "atelier-minimal")
    if not (THEMES / f"{default_theme}.css").exists():
        errors.append(f"shop.json: unknown defaultTheme '{default_theme}'.")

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

    seen_themes: set[str] = set()
    for t in themes:
        tid = t.get("id", "")
        if not tid or tid in seen_themes:
            errors.append(f"themes.json: invalid or duplicate id '{tid}'.")
        seen_themes.add(tid)
        if not (THEMES / f"{tid}.css").exists():
            errors.append(f"themes.json: missing CSS file themes/{tid}.css.")

    return errors, shop, items, themes


def _add_dir_to_zip(zf: zipfile.ZipFile, src_dir: Path, arc_prefix: str) -> None:
    for file_path in sorted(src_dir.rglob("*")):
        if file_path.is_file():
            rel = file_path.relative_to(src_dir)
            zf.write(file_path, f"{arc_prefix}/{rel.as_posix()}")


def build() -> None:
    errors, shop, _items, themes = validate()
    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        raise SystemExit(1)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    downloads_dir = DIST / "downloads"
    downloads_dir.mkdir(parents=True)

    # Copy gallery + storefront + assets
    for filename in ("index.html", "storefront.html", "base.css", "app.js"):
        shutil.copy2(ROOT / filename, DIST / filename)
    for optional in ("GUIDE.md", "README.md"):
        if (ROOT / optional).exists():
            shutil.copy2(ROOT / optional, DIST / optional)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copytree(THEMES, DIST / "themes")
    shutil.copytree(RESOURCES, DIST / "resources")

    # Package 100 individual ready-to-deploy shop ZIPs (each pre-locked to its theme)
    storefront_html = (ROOT / "storefront.html").read_text(encoding="utf-8")
    base_css = (ROOT / "base.css").read_bytes()
    app_js = (ROOT / "app.js").read_bytes()
    guide_bytes = (ROOT / "GUIDE.md").read_bytes() if (ROOT / "GUIDE.md").exists() else b""
    readme_bytes = (ROOT / "README.md").read_bytes() if (ROOT / "README.md").exists() else b""

    for theme in themes:
        tid = theme["id"]
        custom_shop = dict(shop)
        custom_shop["defaultTheme"] = tid
        custom_shop["showThemeSwitcher"] = False
        locked_html = storefront_html.replace(
            'href="themes/atelier-minimal.css"',
            f'href="themes/{tid}.css"',
        )

        zip_path = downloads_dir / f"{tid}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            prefix = f"shop-{tid}"
            zf.writestr(f"{prefix}/index.html", locked_html)
            zf.writestr(f"{prefix}/base.css", base_css)
            zf.writestr(f"{prefix}/app.js", app_js)
            zf.writestr(f"{prefix}/.nojekyll", "")
            zf.write(THEMES / f"{tid}.css", f"{prefix}/themes/{tid}.css")
            zf.writestr(f"{prefix}/resources/shop.json", json.dumps(custom_shop, indent=2))
            zf.write(RESOURCES / "items.json", f"{prefix}/resources/items.json")
            zf.write(RESOURCES / "logo.svg", f"{prefix}/resources/logo.svg")
            _add_dir_to_zip(zf, RESOURCES / "images", f"{prefix}/resources/images")
            if guide_bytes:
                zf.writestr(f"{prefix}/GUIDE.md", guide_bytes)
            if readme_bytes:
                zf.writestr(f"{prefix}/README.md", readme_bytes)

    # Package full 100-theme pack
    pack_path = downloads_dir / "all-100-themes.zip"
    with zipfile.ZipFile(pack_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        prefix = "shop-templates-100"
        for filename in ("index.html", "storefront.html", "base.css", "app.js", "build.py", "generate_themes.py"):
            if (ROOT / filename).exists():
                zf.write(ROOT / filename, f"{prefix}/{filename}")
        for optional in ("GUIDE.md", "README.md", ".nojekyll"):
            if (ROOT / optional).exists():
                zf.write(ROOT / optional, f"{prefix}/{optional}")
        _add_dir_to_zip(zf, THEMES, f"{prefix}/themes")
        _add_dir_to_zip(zf, RESOURCES, f"{prefix}/resources")

    print(
        f"Validated {len(themes)} themes, built {DIST}, "
        f"and packaged {len(themes)} single-theme ZIPs + all-100-themes.zip"
    )


if __name__ == "__main__":
    build()
