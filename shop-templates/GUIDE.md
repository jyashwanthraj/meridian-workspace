# Complete Guide — 100 Free Static Shop Templates

Welcome! Every template in this collection is **free to download, customize, and deploy** with **zero build tools**, **zero npm packages**, and **no database required**.

Live gallery: **https://jyashwanthraj.github.io/meridian-workspace/**

---

## 1. Quick Start (3 Minutes)

1. **Pick a theme** from the live gallery and click **ZIP** to download your ready-to-use shop kit (pre-configured with that theme), **or** click **Download Full 100-Theme Pack** (`all-100-themes.zip`).
2. **Unzip** the downloaded folder. Inside you'll see:
   ```text
   shop-<theme-name>/
   ├── index.html          # Your live storefront page
   ├── base.css            # Responsive layout, cards, cart drawer & modal
   ├── app.js              # Loads resources/, search, filters & cart
   ├── themes/<theme>.css  # Your chosen theme colors, fonts & shapes
   ├── .nojekyll           # Ensures GitHub Pages serves everything cleanly
   └── resources/          # <-- The ONLY folder you need to edit!
       ├── logo.svg        # Your shop logo
       ├── shop.json       # Shop name, tagline, contact, currency, WhatsApp
       ├── items.json      # Your product / menu catalog
       └── images/         # Your product photos (.jpg, .png, .webp, .svg)
   ```
3. **Preview locally** before publishing:
   ```bash
   python3 -m http.server 8000
   ```
   Open `http://127.0.0.1:8000` in your browser.

---

## 2. Customizing Your Shop (`resources/`)

### A. Replace your logo
Replace `resources/logo.svg` with your own logo file (`.svg`, `.png`, or `.webp`). If you use a `.png`, update `"logo"` inside `resources/shop.json`:
```json
"logo": "resources/logo.png"
```

### B. Edit shop details (`resources/shop.json`)
```json
{
  "name": "My Coffee Shop",
  "tagline": "Small-batch roasted beans & pastries.",
  "defaultTheme": "roast-amber",
  "showThemeSwitcher": false,
  "currency": "$",
  "announcement": "Free delivery on orders over $40",
  "logo": "resources/logo.svg",
  "hero": {
    "eyebrow": "Fresh Daily",
    "headline": "Morning coffee, roasted right.",
    "description": "Order online and pick up fresh or get it delivered.",
    "primaryCta": "View Menu",
    "secondaryCta": "About Us"
  },
  "about": {
    "title": "Our Story",
    "text": "We source single-origin beans directly from family farms."
  },
  "contact": {
    "email": "hello@myshop.com",
    "phone": "+1 (555) 123-4567",
    "whatsapp": "15551234567",
    "address": "123 Main Street, Your City",
    "hours": "Daily: 8:00 AM – 6:00 PM"
  },
  "social": {
    "instagram": "https://instagram.com/yourhandle",
    "twitter": "https://x.com/yourhandle"
  }
}
```
> **Tip:** Set `"showThemeSwitcher": false` before publishing so visitors only see your brand's theme. (Individual theme ZIPs already have this set to `false`!)
>
> **WhatsApp Checkout:** Put your country code + number without `+`, spaces, or dashes (e.g., `"919876543210"` for India or `"15551234567"` for US). When a customer clicks **Order via WhatsApp**, their full itemized cart opens pre-filled in WhatsApp. Leave `"whatsapp": ""` to hide the button.

### C. Add your products (`resources/items.json`)
1. Drop your product photos into `resources/images/` (e.g., `latte.jpg`, `croissant.jpg`).
2. List them in `resources/items.json`:
```json
[
  {
    "id": "coffee-01",
    "name": "House Cold Brew",
    "category": "Drinks",
    "price": 5.50,
    "compareAt": 6.50,
    "badge": "Best Seller",
    "inStock": true,
    "image": "resources/images/cold-brew.jpg",
    "description": "18-hour slow-steeped single-origin cold brew."
  }
]
```
| Field | Required | Notes |
| --- | --- | --- |
| `id` | Yes | Must be unique (e.g., `item-01`, `cake-02`). |
| `name` | Yes | Product title shown on the card and modal. |
| `category` | Yes | Automatically builds filter pills at the top of the catalog. |
| `price` | Yes | Number (no currency symbol; uses `currency` from `shop.json`). |
| `compareAt` | No | Optional crossed-out original price for sales, or `null`. |
| `badge` | No | Optional label (`"New"`, `"Sale"`, `"Best Seller"`), or `null`. |
| `inStock` | Yes | `false` shows a **Sold Out** badge and disables the Add button. |
| `image` | Yes | Relative path like `resources/images/my-item.jpg`. |
| `description` | No | Short description shown on the card and Quick View modal. |

---

## 3. Deploy Free (Pick Any Host)

### Option A: GitHub Pages (Recommended)
1. Create a new **public** repository on GitHub.
2. Upload all files from your unzipped shop folder to the repo (or push via Git).
3. Go to **Settings → Pages → Build and deployment → Source** and pick **Deploy from a branch** → `main` / `/ (root)` → **Save**.
4. Your shop is live in ~1 minute at `https://<username>.github.io/<repo-name>/` with free HTTPS.

### Option B: Netlify (Drag & Drop, 30 Seconds)
1. Sign in to [netlify.com](https://www.netlify.com/).
2. Drag and drop your unzipped shop folder onto **Sites → Deploy manually**.
3. Done — you get an instant HTTPS URL.

### Option C: Vercel
1. Import your GitHub repo at [vercel.com](https://vercel.com/).
2. Leave Framework Preset as **Other** and click **Deploy**.

### Option D: Cloudflare Pages
1. Connect your GitHub repo at [pages.cloudflare.com](https://pages.cloudflare.com/).
2. Leave build command empty and output directory as `/`.

---

## 4. Validate Before Deploying (Full Pack)

If you downloaded the full pack (`all-100-themes.zip`) or cloned this repo, run:
```bash
python3 build.py
```
This checks:
- `resources/shop.json` and `resources/items.json` are valid JSON
- `defaultTheme` exists in `themes/`
- `logo` and every product `image` exist on disk
- No duplicate product IDs or negative prices
- Regenerates `dist/` and all 100 downloadable `.zip` kits

---

## 5. Complete Catalog of All 100 Themes (10 Collections × 10)

### 1. Minimal & Editorial (Light)
`atelier-minimal` · `linen-studio` · `paper-press` · `mono-chalk` · `alabaster-grid` · `gallery-white` · `stone-archive` · `ink-serif` · `ivory-atelier` · `nordic-fog`

### 2. Luxury & Dark (Dark)
`noir-luxe` · `obsidian-gold` · `velvet-night` · `smoked-onyx` · `midnight-velvet` · `carbon-brass` · `graphite-pearl` · `eclipse-rose` · `espresso-dark` · `champagne-noir`

### 3. Botanical & Organic (Light)
`botanical-fresh` · `sage-garden` · `matcha-calm` · `terracotta-leaf` · `olive-grove` · `eucalyptus-mist` · `moss-clay` · `herbarium-cream` · `fern-market` · `meadow-linen`

### 4. Bold & Streetwear (Light & Dark)
`bold-studio` · `swiss-signal` · `cobalt-drop` · `acid-lime` (dark) · `poster-red` · `chrome-block` · `concrete-orange` · `electric-mono` (dark) · `neo-bauhaus` · `vapor-grid` (dark)

### 5. Coastal & Airy (Light)
`coastal-calm` · `horizon-blue` · `driftwood-sand` · `aegean-white` · `sea-glass` · `lagoon-breeze` · `dune-linen` · `harbor-slate` · `shell-cream` · `pacific-mist`

### 6. Cafe, Bakery & Food (Light & Dark)
`roast-amber` · `patisserie-blush` · `pistachio-cream` · `cocoa-artisan` · `saffron-spice` · `espresso-bar` (dark) · `honey-oat` · `bistro-burgundy` · `vanilla-bean` · `citrus-market`

### 7. Beauty & Wellness (Light)
`rosewater-silk` · `pearl-serum` · `lavender-spa` · `blush-mineral` · `oat-milk` · `jade-balm` · `amber-apothecary` · `lotus-mist` · `clay-ritual` · `cloud-skin`

### 8. Tech & Gadgets (Light & Dark)
`silicon-slate` (dark) · `arctic-blue` · `terminal-mint` (dark) · `copper-circuit` (dark) · `titanium-edge` · `quantum-violet` (dark) · `lidar-dark` (dark) · `signal-cyan` · `matte-graphite` (dark) · `pulse-indigo`

### 9. Fashion & Heritage (Light)
`tweed-heritage` · `saffron-silk` · `denim-atelier` · `camel-coat` · `vintage-burgundy` · `retro-ochre` · `indigo-loom` · `suede-warm` · `tartan-green` · `classic-navy`

### 10. Kids & Playful (Light)
`sorbet-pop` · `pastel-berry` · `sunbeam-play` · `mint-cloud` · `peach-studio` · `sky-crayon` · `confetti-paper` · `marigold-craft` · `buttercup-soft` · `coral-spark`

---

## 6. Troubleshooting & FAQ

**Q: Opening `index.html` by double-clicking shows "Could not load resources/".**  
Browsers block `fetch()` requests from `file://` URLs. Run `python3 -m http.server 8000` in the folder and open `http://127.0.0.1:8000`. (When hosted on GitHub Pages, Netlify, or Vercel it works automatically.)

**Q: How do I change the accent color of a theme?**  
Open `themes/<your-theme>.css` and edit `--accent:` to any hex color you like.

**Q: Can I use this for a commercial shop?**  
Yes — completely free to use, modify, and deploy for personal or commercial shops.

**Q: How do I switch currencies (₹, €, £, $)?**  
Change `"currency": "₹"` (or `"€"`, `"£"`, `"$"`) inside `resources/shop.json`.
