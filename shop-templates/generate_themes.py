"""Generate 100 distinct, harmonious storefront CSS themes and resources/themes.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEMES_DIR = ROOT / "themes"
CATALOG_OUT = ROOT / "resources" / "themes.json"

# Format per tuple:
# (id, name, mode, bg, surface, surface_alt, text, muted, border, accent, accent_contrast, badge_bg)
THEME_GROUPS: dict[str, dict[str, object]] = {
    "Minimal & Editorial": {
        "font_display": 'Georgia, "Times New Roman", serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "6px",
        "radius_btn": "4px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "uppercase",
        "btn_tracking": "0.08em",
        "themes": [
            ("atelier-minimal", "Atelier Minimal", "light", "#faf9f6", "#ffffff", "#f2efe9", "#181715", "#6c675e", "#e6e0d6", "#181715", "#faf9f6", "#181715"),
            ("linen-studio", "Linen Studio", "light", "#f7f5f0", "#ffffff", "#ece8df", "#24221e", "#706a60", "#ddd6c9", "#5c5144", "#ffffff", "#5c5144"),
            ("paper-press", "Paper Press", "light", "#fdfcf9", "#ffffff", "#f4f2ec", "#161616", "#666666", "#e0ddd5", "#2b2b2b", "#ffffff", "#2b2b2b"),
            ("mono-chalk", "Mono Chalk", "light", "#f8f8f7", "#ffffff", "#efefef", "#121212", "#626262", "#dcdcdc", "#121212", "#ffffff", "#121212"),
            ("alabaster-grid", "Alabaster Grid", "light", "#f6f6f8", "#ffffff", "#ededf2", "#1c1e24", "#636773", "#dddfe8", "#2d3345", "#ffffff", "#2d3345"),
            ("gallery-white", "Gallery White", "light", "#ffffff", "#fafafa", "#f3f3f3", "#111111", "#686868", "#e5e5e5", "#111111", "#ffffff", "#111111"),
            ("stone-archive", "Stone Archive", "light", "#f1efeb", "#fbfaf8", "#e6e2da", "#22201d", "#6d675f", "#d7d1c6", "#4b463e", "#fbfaf8", "#4b463e"),
            ("ink-serif", "Ink Serif", "light", "#faf8f5", "#ffffff", "#f1ede7", "#141820", "#5d6470", "#e2ddd5", "#1e293b", "#ffffff", "#1e293b"),
            ("ivory-atelier", "Ivory Atelier", "light", "#fcfaf5", "#ffffff", "#f5f0e6", "#231f1a", "#726a5f", "#e8e0d2", "#7c6548", "#ffffff", "#7c6548"),
            ("nordic-fog", "Nordic Fog", "light", "#f3f5f6", "#ffffff", "#e8ecef", "#1c2429", "#5f6e78", "#d7dfe4", "#364958", "#ffffff", "#364958"),
        ],
    },
    "Luxury & Dark": {
        "font_display": 'Georgia, "Palatino Linotype", serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "10px",
        "radius_btn": "999px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.03em",
        "themes": [
            ("noir-luxe", "Noir Luxe", "dark", "#0c0c0f", "#141419", "#1c1c24", "#f3f1ec", "#9a968c", "#2a2830", "#d4b068", "#0c0c0f", "#d4b068"),
            ("obsidian-gold", "Obsidian Gold", "dark", "#09090b", "#111114", "#18181d", "#f5f2eb", "#9c968b", "#26252c", "#e2be72", "#09090b", "#e2be72"),
            ("velvet-night", "Velvet Night", "dark", "#0e0c15", "#161321", "#1f1b2e", "#f2eff8", "#9d94b0", "#2f2942", "#c8a9e6", "#0e0c15", "#c8a9e6"),
            ("smoked-onyx", "Smoked Onyx", "dark", "#101113", "#181a1d", "#22252a", "#eff1f3", "#989fa8", "#2d3239", "#cbd5e1", "#101113", "#cbd5e1"),
            ("midnight-velvet", "Midnight Velvet", "dark", "#090d16", "#111827", "#182235", "#f1f5f9", "#94a3b8", "#253349", "#93c5fd", "#090d16", "#93c5fd"),
            ("carbon-brass", "Carbon Brass", "dark", "#111110", "#1a1917", "#24221e", "#f4f1ea", "#a19a8c", "#322f29", "#c99a51", "#111110", "#c99a51"),
            ("graphite-pearl", "Graphite Pearl", "dark", "#121316", "#1b1d22", "#24272e", "#f3f4f6", "#9ca3af", "#30343d", "#e5e7eb", "#121316", "#e5e7eb"),
            ("eclipse-rose", "Eclipse Rose", "dark", "#120d10", "#1c1419", "#261b22", "#f6edf1", "#aa939e", "#382630", "#e2a3b7", "#120d10", "#e2a3b7"),
            ("espresso-dark", "Espresso Dark", "dark", "#120e0b", "#1c1612", "#261e18", "#f5efe8", "#a8988a", "#382b22", "#d6a473", "#120e0b", "#d6a473"),
            ("champagne-noir", "Champagne Noir", "dark", "#0f0e0d", "#181614", "#221f1c", "#f6f2e9", "#a39a8c", "#322d27", "#e8d5a8", "#0f0e0d", "#e8d5a8"),
        ],
    },
    "Botanical & Organic": {
        "font_display": '"Palatino Linotype", Georgia, serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "18px",
        "radius_btn": "999px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.01em",
        "themes": [
            ("botanical-fresh", "Botanical Fresh", "light", "#f6f4ee", "#fdfcf8", "#e8ece3", "#203025", "#5c6c60", "#d7ddd0", "#3d6148", "#fdfcf8", "#b86240"),
            ("sage-garden", "Sage Garden", "light", "#f3f6f2", "#fcfdfb", "#e5ece3", "#1e2e24", "#586b5e", "#d1ddd0", "#4f7359", "#ffffff", "#4f7359"),
            ("matcha-calm", "Matcha Calm", "light", "#f5f7f0", "#fefef9", "#e7ecd9", "#242e1b", "#606b52", "#d6dec2", "#5f7a3e", "#ffffff", "#5f7a3e"),
            ("terracotta-leaf", "Terracotta Leaf", "light", "#f8f3ee", "#fffcf9", "#efe4d9", "#2f221b", "#755f52", "#e2d2c3", "#b85d3b", "#ffffff", "#3e5f47"),
            ("olive-grove", "Olive Grove", "light", "#f6f5ef", "#fdfdf9", "#e9e7da", "#282b1d", "#666a55", "#dad7c5", "#5c6638", "#ffffff", "#5c6638"),
            ("eucalyptus-mist", "Eucalyptus Mist", "light", "#f2f6f5", "#fbfdfd", "#e2ecea", "#1b2e2b", "#546e69", "#cde0dc", "#386b63", "#ffffff", "#386b63"),
            ("moss-clay", "Moss & Clay", "light", "#f4f2ec", "#fcfbf7", "#e8e3d9", "#232920", "#64695f", "#d8d2c6", "#4a5d3f", "#ffffff", "#9f6448"),
            ("herbarium-cream", "Herbarium Cream", "light", "#faf6ef", "#fffdf9", "#f0e8da", "#262c22", "#686c60", "#e1d7c5", "#4c6a4a", "#ffffff", "#4c6a4a"),
            ("fern-market", "Fern Market", "light", "#f1f5f1", "#fbfdfb", "#e1ebe1", "#182b1f", "#526a5b", "#ccdccc", "#2e6b44", "#ffffff", "#2e6b44"),
            ("meadow-linen", "Meadow Linen", "light", "#f7f6f0", "#fdfdf9", "#ecead9", "#262a20", "#666c5c", "#dcdac4", "#6a7b45", "#ffffff", "#6a7b45"),
        ],
    },
    "Bold & Streetwear": {
        "font_display": '-apple-system, BlinkMacSystemFont, "Helvetica Neue", "Inter", sans-serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "0px",
        "radius_btn": "0px",
        "radius_pill": "0px",
        "border_width": "1.5px",
        "btn_transform": "uppercase",
        "btn_tracking": "0.09em",
        "themes": [
            ("bold-studio", "Bold Studio", "light", "#f5f5f5", "#ffffff", "#ebebeb", "#0a0a0a", "#525252", "#0a0a0a", "#ff441f", "#ffffff", "#ff441f"),
            ("swiss-signal", "Swiss Signal", "light", "#f7f7f5", "#ffffff", "#ededeb", "#111111", "#555555", "#111111", "#d90429", "#ffffff", "#d90429"),
            ("cobalt-drop", "Cobalt Drop", "light", "#f4f6fa", "#ffffff", "#e8edf5", "#0a0e1a", "#4a5168", "#0a0e1a", "#1d4ed8", "#ffffff", "#1d4ed8"),
            ("acid-lime", "Acid Lime", "dark", "#0b0d0a", "#141712", "#1e221b", "#f4f7f0", "#9aa393", "#c8ff3c", "#c8ff3c", "#0b0d0a", "#c8ff3c"),
            ("poster-red", "Poster Red", "light", "#fff9f5", "#ffffff", "#ffece2", "#141110", "#5b514e", "#141110", "#e63946", "#ffffff", "#141110"),
            ("chrome-block", "Chrome Block", "light", "#f0f1f3", "#ffffff", "#e3e5ea", "#0d0f14", "#4f5563", "#0d0f14", "#0d0f14", "#ffffff", "#2563eb"),
            ("concrete-orange", "Concrete Orange", "light", "#eaeae6", "#f7f7f4", "#dfdfd8", "#141414", "#545450", "#141414", "#ea580c", "#ffffff", "#ea580c"),
            ("electric-mono", "Electric Mono", "dark", "#0a0a0a", "#141414", "#1f1f1f", "#ffffff", "#a3a3a3", "#ffffff", "#00e5ff", "#0a0a0a", "#00e5ff"),
            ("neo-bauhaus", "Neo Bauhaus", "light", "#f7f3e8", "#fffdf7", "#ebe5d3", "#121212", "#54514a", "#121212", "#0055ff", "#ffffff", "#eab308"),
            ("vapor-grid", "Vapor Grid", "dark", "#0d0b1a", "#16122c", "#211b40", "#f4f0ff", "#a49bc2", "#ff4fd8", "#ff4fd8", "#0d0b1a", "#00e5ff"),
        ],
    },
    "Coastal & Airy": {
        "font_display": '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "14px",
        "radius_btn": "10px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.01em",
        "themes": [
            ("coastal-calm", "Coastal Calm", "light", "#f4f7f9", "#ffffff", "#e7eef3", "#1b2d3b", "#587082", "#d4e0e8", "#246a8c", "#ffffff", "#246a8c"),
            ("horizon-blue", "Horizon Blue", "light", "#f3f7fc", "#ffffff", "#e4edf8", "#162a42", "#556c87", "#cedced", "#1d5fa7", "#ffffff", "#1d5fa7"),
            ("driftwood-sand", "Driftwood Sand", "light", "#f6f3ee", "#fdfcfa", "#ece6dc", "#263038", "#66717a", "#dbd4c8", "#4d6d7a", "#ffffff", "#4d6d7a"),
            ("aegean-white", "Aegean White", "light", "#f7fafd", "#ffffff", "#e7f0f9", "#13293d", "#516b82", "#d0dfec", "#0284c7", "#ffffff", "#0284c7"),
            ("sea-glass", "Sea Glass", "light", "#f2f8f7", "#fcfffe", "#e1efed", "#16302f", "#53706e", "#cbe0de", "#0d7377", "#ffffff", "#0d7377"),
            ("lagoon-breeze", "Lagoon Breeze", "light", "#f1f7f8", "#ffffff", "#e0eef0", "#172d33", "#526f78", "#cae0e3", "#0e7490", "#ffffff", "#0e7490"),
            ("dune-linen", "Dune Linen", "light", "#f8f5f0", "#fefdfb", "#efe9df", "#2a2c2e", "#6a6e73", "#e0d8cc", "#3b6e8c", "#ffffff", "#3b6e8c"),
            ("harbor-slate", "Harbor Slate", "light", "#f2f4f7", "#ffffff", "#e4e8ee", "#1d2733", "#5b6778", "#cfd6e0", "#335c81", "#ffffff", "#335c81"),
            ("shell-cream", "Shell Cream", "light", "#faf7f4", "#fffefd", "#f1ebe5", "#243038", "#68737b", "#e3dad1", "#3a7ca5", "#ffffff", "#3a7ca5"),
            ("pacific-mist", "Pacific Mist", "light", "#f2f6f8", "#fbfdfe", "#e2ebef", "#1a2b34", "#596d78", "#cedbe2", "#2c6975", "#ffffff", "#2c6975"),
        ],
    },
    "Cafe, Bakery & Food": {
        "font_display": 'Georgia, "Times New Roman", serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "12px",
        "radius_btn": "8px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.02em",
        "themes": [
            ("roast-amber", "Roast Amber", "light", "#f7f2eb", "#fffcf8", "#ece2d4", "#2b1d12", "#705948", "#dfd0be", "#9a5422", "#ffffff", "#9a5422"),
            ("patisserie-blush", "Patisserie Blush", "light", "#fdf6f4", "#ffffff", "#f5e5e0", "#2f1e1c", "#785f5b", "#e8d2cc", "#b55d52", "#ffffff", "#b55d52"),
            ("pistachio-cream", "Pistachio Cream", "light", "#f5f7f2", "#fdfef9", "#e6ecd9", "#242c1c", "#626b56", "#d6dec6", "#5e7c44", "#ffffff", "#5e7c44"),
            ("cocoa-artisan", "Cocoa Artisan", "light", "#f5f0ec", "#fdfaf7", "#e8ded6", "#291b14", "#6f5b51", "#d9cbc0", "#6c3f26", "#ffffff", "#6c3f26"),
            ("saffron-spice", "Saffron Spice", "light", "#fcf7ee", "#fffdf8", "#f4e8d2", "#2d2010", "#766146", "#e6d4b3", "#c46d0e", "#ffffff", "#c46d0e"),
            ("espresso-bar", "Espresso Bar", "dark", "#14100d", "#1e1813", "#29211a", "#f5eee6", "#aa9888", "#3b2f26", "#d48d4e", "#14100d", "#d48d4e"),
            ("honey-oat", "Honey Oat", "light", "#faf6ec", "#fffdf7", "#f2e9d3", "#2c2414", "#71654d", "#e3d6b8", "#b37c1c", "#ffffff", "#b37c1c"),
            ("bistro-burgundy", "Bistro Burgundy", "light", "#faf5f4", "#fffcfc", "#f2e5e3", "#2a1718", "#73585a", "#e4d1ce", "#7c2632", "#ffffff", "#7c2632"),
            ("vanilla-bean", "Vanilla Bean", "light", "#fbf8f1", "#ffffff", "#f1eadc", "#262018", "#6d6355", "#e2d8c5", "#6e5638", "#ffffff", "#6e5638"),
            ("citrus-market", "Citrus Market", "light", "#fdfaf2", "#ffffff", "#f7edd7", "#232116", "#6c6851", "#e8dbb9", "#d97706", "#ffffff", "#15803d"),
        ],
    },
    "Beauty & Wellness": {
        "font_display": '"Palatino Linotype", Georgia, serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "16px",
        "radius_btn": "999px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.02em",
        "themes": [
            ("rosewater-silk", "Rosewater Silk", "light", "#fbf5f6", "#fffdfd", "#f3e5e8", "#2d1d21", "#785e64", "#e7d2d7", "#a85269", "#ffffff", "#a85269"),
            ("pearl-serum", "Pearl Serum", "light", "#f9f8fa", "#ffffff", "#efedf2", "#222026", "#696570", "#e0dde6", "#5b4f6e", "#ffffff", "#5b4f6e"),
            ("lavender-spa", "Lavender Spa", "light", "#f6f4fa", "#fdfcff", "#ebe6f4", "#231e30", "#685f7a", "#d9d2e6", "#6b5099", "#ffffff", "#6b5099"),
            ("blush-mineral", "Blush Mineral", "light", "#faf4f2", "#fffdfd", "#f1e3df", "#2d201d", "#78625d", "#e4d1cc", "#b06557", "#ffffff", "#b06557"),
            ("oat-milk", "Oat Milk", "light", "#f8f6f2", "#fefdfb", "#efeae2", "#272420", "#6e685f", "#e0d9ce", "#7d6b57", "#ffffff", "#7d6b57"),
            ("jade-balm", "Jade Balm", "light", "#f3f7f5", "#fcfefd", "#e3ede8", "#1a2b25", "#566c63", "#cddcd5", "#2f7460", "#ffffff", "#2f7460"),
            ("amber-apothecary", "Amber Apothecary", "light", "#f9f4ed", "#fffcf8", "#efe5d6", "#291e14", "#705d4b", "#e1d1be", "#8e5120", "#ffffff", "#8e5120"),
            ("lotus-mist", "Lotus Mist", "light", "#faf6f9", "#fffdfe", "#f2e8ef", "#291f26", "#72616d", "#e4d6df", "#9a5078", "#ffffff", "#9a5078"),
            ("clay-ritual", "Clay Ritual", "light", "#f6f2ee", "#fdfbf8", "#eae1d9", "#28201b", "#6e6056", "#dbd0c6", "#945a42", "#ffffff", "#945a42"),
            ("cloud-skin", "Cloud Skin", "light", "#f6f8fb", "#ffffff", "#e9eef5", "#1c2633", "#5e6c7e", "#d5dde8", "#4f6d9a", "#ffffff", "#4f6d9a"),
        ],
    },
    "Tech & Gadgets": {
        "font_display": '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "10px",
        "radius_btn": "8px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "none",
        "btn_tracking": "0.01em",
        "themes": [
            ("silicon-slate", "Silicon Slate", "dark", "#090b10", "#11151d", "#181e29", "#f1f5f9", "#94a3b8", "#252e3d", "#38bdf8", "#090b10", "#38bdf8"),
            ("arctic-blue", "Arctic Blue", "light", "#f3f6fb", "#ffffff", "#e6ecf5", "#0f172a", "#475569", "#cbd5e1", "#0284c7", "#ffffff", "#0284c7"),
            ("terminal-mint", "Terminal Mint", "dark", "#080c0a", "#101713", "#16211b", "#e8f5ee", "#8fa89a", "#22332a", "#34d399", "#080c0a", "#34d399"),
            ("copper-circuit", "Copper Circuit", "dark", "#0d0c0b", "#161412", "#201d19", "#f4efe9", "#a3988c", "#322c26", "#f97316", "#0d0c0b", "#f97316"),
            ("titanium-edge", "Titanium Edge", "light", "#f4f4f6", "#ffffff", "#e7e8ec", "#14161b", "#596070", "#d4d6de", "#334155", "#ffffff", "#334155"),
            ("quantum-violet", "Quantum Violet", "dark", "#090910", "#12121d", "#1a1a2a", "#f4f3ff", "#9b96b8", "#2c2a44", "#818cf8", "#090910", "#818cf8"),
            ("lidar-dark", "LiDAR Dark", "dark", "#07080a", "#0f1115", "#171a20", "#eef1f4", "#8e96a3", "#252a33", "#22d3ee", "#07080a", "#22d3ee"),
            ("signal-cyan", "Signal Cyan", "light", "#f2f8fa", "#ffffff", "#e1eff4", "#0e242e", "#4d6b78", "#c7dee6", "#0891b2", "#ffffff", "#0891b2"),
            ("matte-graphite", "Matte Graphite", "dark", "#0f1012", "#181a1e", "#22252b", "#f3f4f6", "#9ca3af", "#2f333c", "#60a5fa", "#0f1012", "#60a5fa"),
            ("pulse-indigo", "Pulse Indigo", "light", "#f5f5fc", "#ffffff", "#e8e9f7", "#161736", "#575982", "#d2d4eb", "#4f46e5", "#ffffff", "#4f46e5"),
        ],
    },
    "Fashion & Heritage": {
        "font_display": 'Georgia, "Times New Roman", serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "4px",
        "radius_btn": "2px",
        "radius_pill": "999px",
        "border_width": "1px",
        "btn_transform": "uppercase",
        "btn_tracking": "0.07em",
        "themes": [
            ("tweed-heritage", "Tweed Heritage", "light", "#f4f1ea", "#fcfaf6", "#e7e1d4", "#24211a", "#696254", "#d6ceb9", "#4f4432", "#ffffff", "#4f4432"),
            ("saffron-silk", "Saffron Silk", "light", "#fbf6ee", "#fffdf9", "#f2e7d3", "#291e12", "#725e47", "#e3d3b8", "#b45309", "#ffffff", "#b45309"),
            ("denim-atelier", "Denim Atelier", "light", "#f3f5f9", "#ffffff", "#e3e8f2", "#172336", "#56647a", "#ccd5e3", "#27476e", "#ffffff", "#27476e"),
            ("camel-coat", "Camel Coat", "light", "#f8f3eb", "#fffdfa", "#ede3d4", "#2b2016", "#705d4a", "#dfd0bc", "#9c6f44", "#ffffff", "#9c6f44"),
            ("vintage-burgundy", "Vintage Burgundy", "light", "#f8f2f2", "#fffdfd", "#ede0e0", "#291818", "#705656", "#dec9c9", "#6e242a", "#ffffff", "#6e242a"),
            ("retro-ochre", "Retro Ochre", "light", "#f7f3e8", "#fdfbf4", "#ece4ce", "#282214", "#6b6148", "#ddd1b0", "#a16207", "#ffffff", "#a16207"),
            ("indigo-loom", "Indigo Loom", "light", "#f2f4f8", "#fdfeff", "#e2e6f0", "#171d30", "#555d78", "#cbd2e3", "#2c3e75", "#ffffff", "#2c3e75"),
            ("suede-warm", "Suede Warm", "light", "#f5f0ea", "#fcf9f5", "#e8dfd3", "#281e15", "#6c5b4c", "#d9cbb9", "#7c5338", "#ffffff", "#7c5338"),
            ("tartan-green", "Tartan Green", "light", "#f2f5f2", "#fcfdfc", "#e2eae2", "#16261d", "#516659", "#cbd9ce", "#1f4e36", "#ffffff", "#1f4e36"),
            ("classic-navy", "Classic Navy", "light", "#f4f6fa", "#ffffff", "#e5eaf2", "#111c2d", "#526075", "#cdd6e3", "#1e3a5f", "#ffffff", "#1e3a5f"),
        ],
    },
    "Kids & Playful": {
        "font_display": '-apple-system, BlinkMacSystemFont, "SF Pro Rounded", "Inter", sans-serif',
        "font_body": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
        "radius_card": "20px",
        "radius_btn": "999px",
        "radius_pill": "999px",
        "border_width": "1.5px",
        "btn_transform": "none",
        "btn_tracking": "0.01em",
        "themes": [
            ("sorbet-pop", "Sorbet Pop", "light", "#fff7f5", "#ffffff", "#ffece8", "#2b1d24", "#78606b", "#f4d4dc", "#e11d74", "#ffffff", "#f97316"),
            ("pastel-berry", "Pastel Berry", "light", "#faf4fb", "#ffffff", "#f2e5f5", "#291c2f", "#735d7d", "#e4d1eb", "#9333ea", "#ffffff", "#db2777"),
            ("sunbeam-play", "Sunbeam Play", "light", "#fffbef", "#ffffff", "#fff2cc", "#2b2410", "#766944", "#f0dfaa", "#d97706", "#ffffff", "#0284c7"),
            ("mint-cloud", "Mint Cloud", "light", "#f2fbf8", "#ffffff", "#e1f5ee", "#142d26", "#507067", "#c6e6da", "#059669", "#ffffff", "#059669"),
            ("peach-studio", "Peach Studio", "light", "#fff6f0", "#ffffff", "#ffe8da", "#2e1f17", "#7a6155", "#f2d3c2", "#ea580c", "#ffffff", "#ea580c"),
            ("sky-crayon", "Sky Crayon", "light", "#f2f8ff", "#ffffff", "#e0efff", "#14263b", "#506a88", "#c4dcf5", "#2563eb", "#ffffff", "#2563eb"),
            ("confetti-paper", "Confetti Paper", "light", "#fdfaf6", "#ffffff", "#f5ede2", "#221e28", "#6b6375", "#e6d8c5", "#db2777", "#ffffff", "#0891b2"),
            ("marigold-craft", "Marigold Craft", "light", "#fef8ef", "#ffffff", "#fcecd2", "#2b2112", "#756347", "#edd4ae", "#c2410c", "#ffffff", "#ca8a04"),
            ("buttercup-soft", "Buttercup Soft", "light", "#fcfbf2", "#ffffff", "#f6f2d9", "#282516", "#6e694f", "#e6e0ba", "#ca8a04", "#ffffff", "#16a34a"),
            ("coral-spark", "Coral Spark", "light", "#fff5f4", "#ffffff", "#ffe5e2", "#2e1b19", "#7c5e5a", "#f2cbc6", "#e11d48", "#ffffff", "#e11d48"),
        ],
    },
}


def write_themes() -> list[dict[str, str]]:
    THEMES_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale CSS files not in the canonical 100 list? No, overwrite cleanly.
    catalog: list[dict[str, str]] = []

    for category, cfg in THEME_GROUPS.items():
        for (
            theme_id,
            name,
            mode,
            bg,
            surface,
            surface_alt,
            text,
            muted,
            border,
            accent,
            accent_contrast,
            badge_bg,
        ) in cfg["themes"]:
            is_dark = mode == "dark"
            shadow_card = (
                "0 4px 18px rgba(0, 0, 0, 0.32)"
                if is_dark
                else ("4px 4px 0px #0a0a0a" if category == "Bold & Streetwear" and not is_dark else "0 2px 10px rgba(0, 0, 0, 0.05)")
            )
            shadow_hover = (
                "0 18px 40px rgba(0, 0, 0, 0.55)"
                if is_dark
                else ("7px 7px 0px #0a0a0a" if category == "Bold & Streetwear" and not is_dark else "0 14px 32px rgba(0, 0, 0, 0.10)")
            )
            hero_grad = (
                f"radial-gradient(circle at 82% 20%, color-mix(in srgb, {accent} 18%, transparent), transparent 55%), linear-gradient(160deg, {surface_alt} 0%, {bg} 100%)"
                if is_dark
                else f"linear-gradient(135deg, {surface_alt} 0%, {surface} 58%, {bg} 100%)"
            )
            badge_text = "#0c0c0f" if is_dark and badge_bg not in ("#141110", "#0a0a0a") else "#ffffff"
            if not is_dark and badge_bg in ("#eab308",):
                badge_text = "#121212"

            css = f"""/* Theme: {name} ({category} · {mode.title()}) */
:root {{
  --bg: {bg};
  --surface: {surface};
  --surface-alt: {surface_alt};
  --text: {text};
  --muted: {muted};
  --border: {border};
  --accent: {accent};
  --accent-contrast: {accent_contrast};
  --accent-soft: color-mix(in srgb, {accent} 14%, transparent);
  --announcement-bg: {accent if is_dark else text};
  --announcement-text: {accent_contrast if is_dark else bg};
  --badge-bg: {badge_bg};
  --badge-text: {badge_text};
  --hero-gradient: {hero_grad};
  --font-display: {cfg["font_display"]};
  --font-body: {cfg["font_body"]};
  --radius-card: {cfg["radius_card"]};
  --radius-btn: {cfg["radius_btn"]};
  --radius-pill: {cfg["radius_pill"]};
  --shadow-card: {shadow_card};
  --shadow-hover: {shadow_hover};
  --border-width: {cfg["border_width"]};
  --btn-transform: {cfg["btn_transform"]};
  --btn-tracking: {cfg["btn_tracking"]};
}}
"""
            (THEMES_DIR / f"{theme_id}.css").write_text(css, encoding="utf-8")
            catalog.append(
                {
                    "id": theme_id,
                    "name": name,
                    "category": category,
                    "mode": mode,
                    "bg": bg,
                    "surface": surface,
                    "surfaceAlt": surface_alt,
                    "text": text,
                    "accent": accent,
                    "css": f"themes/{theme_id}.css",
                    "zip": f"downloads/{theme_id}.zip",
                }
            )

    CATALOG_OUT.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    print(f"Generated {len(catalog)} themes in {THEMES_DIR} and catalog at {CATALOG_OUT}")
    return catalog


if __name__ == "__main__":
    write_themes()
