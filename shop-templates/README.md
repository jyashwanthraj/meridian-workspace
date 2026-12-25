# Shop Templates — 100 Free Static Storefront Themes

A free, zero-build collection of **100 ready-to-use storefront templates** across **10 curated collections**. Drop your **logo**, **shop info**, and **product images** into `resources/` and deploy anywhere in minutes.

* **Live Gallery & Downloads:** https://jyashwanthraj.github.io/meridian-workspace/
* **Full Setup & Hosting Guide:** [GUIDE.md](GUIDE.md)

## Quick Preview Locally

```bash
cd shop-templates
python3 generate_themes.py   # regenerates all 100 CSS themes + resources/themes.json
python3 build.py             # validates resources/, builds dist/ + 100 ZIP kits
python3 -m http.server 8000 --directory dist
```
Open `http://127.0.0.1:8000` to browse all 100 themes, preview any theme live, and download individual ZIPs or the complete 100-theme pack.

See [GUIDE.md](GUIDE.md) for customization details (`resources/shop.json`, `resources/items.json`, `resources/logo.svg`, WhatsApp checkout) and free deployment steps for GitHub Pages, Netlify, Vercel, and Cloudflare Pages.
