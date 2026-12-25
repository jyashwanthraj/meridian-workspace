# Shop Templates — 5-Theme Static Storefront

A zero-build, professional static storefront template designed so any shop owner can drop their **logo**, **shop details**, and **product images** into the `resources/` folder and publish anywhere (GitHub Pages, Netlify, Vercel, S3, Cloudflare Pages).

## Included Themes (`themes/`)
1. **`atelier-minimal`** — Luxury light editorial (warm ivory, serif headings, sharp details)
2. **`noir-luxe`** — Deep obsidian & champagne gold dark boutique
3. **`botanical-fresh`** — Organic sage green, cream & terracotta natural-goods vibe
4. **`bold-studio`** — High-contrast Swiss modern / streetwear & studio drops
5. **`coastal-calm`** — Airy slate blue, sand & crisp white lifestyle storefront

## 3-Step Shop Setup

1. **Replace your logo:** drop your logo at `resources/logo.svg` (or `.png` and update `"logo"` in `resources/shop.json`).
2. **Edit shop info:** update `resources/shop.json` (shop name, tagline, `defaultTheme`, currency, contact, hours, WhatsApp number, set `"showThemeSwitcher": false` before going live).
3. **Add your items & photos:** put product images inside `resources/images/` and list them in `resources/items.json`.

## Preview Locally

```bash
cd shop-templates
python3 -m http.server 8000
```
Open `http://127.0.0.1:8000` and switch between all 5 themes using the top preview bar.

## Validate & Bundle for Deployment

```bash
python3 build.py
```
This verifies that all theme names, logo paths, item IDs, prices, and image files exist, then outputs a clean deployable site into `dist/`.
