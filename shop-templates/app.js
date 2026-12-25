/* Static storefront loader — supports 100 themes via resources/themes.json + ?theme=<id> */
const state = {
  shop: null,
  items: [],
  themes: [],
  category: "All",
  search: "",
  cart: [],
  activeModalItem: null,
};

const $ = (id) => document.getElementById(id);

function money(amount) {
  const symbol = (state.shop && state.shop.currency) || "$";
  return `${symbol}${Number(amount).toFixed(2)}`;
}

function showToast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.style.display = "block";
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => { el.style.display = "none"; }, 2200);
}

function setTheme(themeId, updateUrl = true) {
  const found = state.themes.find((t) => t.id === themeId);
  const valid = found ? found.id : (state.themes[0]?.id || "atelier-minimal");
  $("themeStylesheet").setAttribute("href", `themes/${valid}.css`);
  localStorage.setItem("shop_selected_theme", valid);

  const select = $("themeSelect");
  if (select && select.value !== valid) select.value = valid;

  const dlZip = $("downloadActiveZip");
  const dlCss = $("downloadActiveCss");
  if (dlZip) dlZip.href = `downloads/${valid}.zip`;
  if (dlCss) dlCss.href = `themes/${valid}.css`;

  if (updateUrl && window.history && window.history.replaceState) {
    const url = new URL(window.location.href);
    url.searchParams.set("theme", valid);
    window.history.replaceState({}, "", url.toString());
  }
}

function renderThemeBar() {
  if (!state.shop.showThemeSwitcher) {
    $("themeBar").hidden = true;
    return;
  }
  $("themeBar").hidden = false;
  const select = $("themeSelect");
  if (!select) return;
  select.innerHTML = "";
  const grouped = {};
  for (const t of state.themes) {
    if (!grouped[t.category]) grouped[t.category] = [];
    grouped[t.category].push(t);
  }
  for (const [category, items] of Object.entries(grouped)) {
    const group = document.createElement("optgroup");
    group.label = category;
    for (const t of items) {
      const opt = document.createElement("option");
      opt.value = t.id;
      opt.textContent = `${t.name} (${t.mode})`;
      group.appendChild(opt);
    }
    select.appendChild(group);
  }
  select.addEventListener("change", (e) => setTheme(e.target.value));
}

function renderShopInfo() {
  const s = state.shop;
  document.title = s.name || "Shop";

  if (s.announcement) {
    $("announcementBar").textContent = s.announcement;
    $("announcementBar").hidden = false;
  }

  const logo = $("brandLogo");
  if (s.logo) {
    logo.src = s.logo;
    logo.alt = `${s.name} logo`;
    logo.hidden = false;
    logo.onerror = () => { logo.hidden = true; };
    $("brandName").textContent = s.logo.toLowerCase().endsWith(".svg") ? "" : s.name;
  } else {
    $("brandName").textContent = s.name;
  }

  $("heroEyebrow").textContent = s.hero?.eyebrow || "";
  $("heroHeadline").textContent = s.hero?.headline || s.name;
  $("heroDescription").textContent = s.hero?.description || s.tagline || "";
  $("heroPrimaryCta").textContent = s.hero?.primaryCta || "Shop Collection";
  $("heroSecondaryCta").textContent = s.hero?.secondaryCta || "Our Story";

  const featured = state.items.find((i) => i.image);
  if (featured) {
    $("heroImage").src = featured.image;
    $("heroImage").alt = featured.name;
  }

  $("aboutTitle").textContent = s.about?.title || "About Us";
  $("aboutText").textContent = s.about?.text || s.tagline || "";

  $("footerName").textContent = s.name;
  $("footerTagline").textContent = s.tagline || "";
  $("footerAddress").textContent = s.contact?.address || "";
  $("footerHours").textContent = s.contact?.hours || "";

  if (s.contact?.email) {
    $("footerEmail").textContent = s.contact.email;
    $("footerEmail").href = `mailto:${s.contact.email}`;
  }
  if (s.contact?.phone) {
    $("footerPhone").textContent = s.contact.phone;
    $("footerPhone").href = `tel:${s.contact.phone}`;
  }

  const social = $("footerSocial");
  social.innerHTML = "";
  for (const [label, url] of Object.entries(s.social || {})) {
    const a = document.createElement("a");
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener";
    a.textContent = label.charAt(0).toUpperCase() + label.slice(1);
    social.appendChild(a);
  }

  $("footerCopy").textContent = `© ${new Date().getFullYear()} ${s.name}. All rights reserved.`;
}

function renderCategories() {
  const cats = ["All", ...new Set(state.items.map((i) => i.category).filter(Boolean))];
  const container = $("categoryPills");
  container.innerHTML = "";
  for (const cat of cats) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `cat-pill${state.category === cat ? " active" : ""}`;
    btn.textContent = cat;
    btn.addEventListener("click", () => {
      state.category = cat;
      renderCategories();
      renderProducts();
    });
    container.appendChild(btn);
  }
}

function renderProducts() {
  const q = state.search.trim().toLowerCase();
  const filtered = state.items.filter((item) => {
    if (state.category !== "All" && item.category !== state.category) return false;
    if (q && !`${item.name} ${item.category} ${item.description}`.toLowerCase().includes(q)) {
      return false;
    }
    return true;
  });

  $("catalogCount").textContent = `${filtered.length} of ${state.items.length} items`;
  const grid = $("productGrid");
  grid.innerHTML = "";

  if (!filtered.length) {
    grid.innerHTML = `<p style="color:var(--muted);">No items match your search.</p>`;
    return;
  }

  for (const item of filtered) {
    const card = document.createElement("article");
    card.className = "product-card";
    const badgeHtml = !item.inStock
      ? `<span class="product-badge sold">Sold Out</span>`
      : item.badge
        ? `<span class="product-badge">${item.badge}</span>`
        : "";
    const compareHtml = item.compareAt
      ? `<span class="compare-price">${money(item.compareAt)}</span>`
      : "";

    card.innerHTML = `
      <div class="product-media">
        ${badgeHtml}
        <img src="${item.image}" alt="${item.name}" loading="lazy" />
      </div>
      <div class="product-body">
        <div class="product-cat">${item.category || "Item"}</div>
        <h3 class="product-title">${item.name}</h3>
        <p class="product-desc">${item.description || ""}</p>
        <div class="product-foot">
          <div class="price">${money(item.price)}${compareHtml}</div>
          <button class="add-btn" type="button" ${item.inStock ? "" : "disabled"}>
            ${item.inStock ? "Add" : "Sold Out"}
          </button>
        </div>
      </div>
    `;
    card.querySelector(".product-media").addEventListener("click", () => openModal(item));
    card.querySelector(".add-btn").addEventListener("click", () => addToCart(item));
    grid.appendChild(card);
  }
}

function addToCart(item) {
  if (!item.inStock) return;
  const existing = state.cart.find((c) => c.id === item.id);
  if (existing) existing.qty += 1;
  else state.cart.push({ ...item, qty: 1 });
  renderCart();
  showToast(`Added ${item.name}`);
}

function buildOrderSummary() {
  const lines = [`Order from ${state.shop.name}:`];
  let total = 0;
  for (const c of state.cart) {
    const line = c.price * c.qty;
    total += line;
    lines.push(`- ${c.qty}x ${c.name} (${money(line)})`);
  }
  lines.push(`Subtotal: ${money(total)}`);
  return lines.join("\n");
}

function renderCart() {
  const totalCount = state.cart.reduce((sum, c) => sum + c.qty, 0);
  const subtotal = state.cart.reduce((sum, c) => sum + c.price * c.qty, 0);
  $("cartCount").textContent = String(totalCount);
  $("cartSubtotal").textContent = money(subtotal);

  const container = $("cartItems");
  container.innerHTML = "";
  if (!state.cart.length) {
    container.innerHTML = `<p style="color:var(--muted);">Your cart is empty.</p>`;
    $("whatsappBtn").hidden = true;
    return;
  }

  for (const item of state.cart) {
    const row = document.createElement("div");
    row.className = "cart-item";
    row.innerHTML = `
      <img src="${item.image}" alt="${item.name}" />
      <div>
        <div style="font-weight:600;font-size:14px;">${item.name}</div>
        <div style="font-size:12.5px;color:var(--muted);">${money(item.price)}</div>
        <div class="qty-row">
          <button class="qty-btn" data-act="dec" type="button">−</button>
          <span>${item.qty}</span>
          <button class="qty-btn" data-act="inc" type="button">+</button>
        </div>
      </div>
      <div style="font-weight:600;font-size:14px;">${money(item.price * item.qty)}</div>
    `;
    row.querySelector('[data-act="dec"]').addEventListener("click", () => {
      item.qty -= 1;
      if (item.qty <= 0) state.cart = state.cart.filter((c) => c.id !== item.id);
      renderCart();
    });
    row.querySelector('[data-act="inc"]').addEventListener("click", () => {
      item.qty += 1;
      renderCart();
    });
    container.appendChild(row);
  }

  const wa = state.shop?.contact?.whatsapp;
  if (wa) {
    const btn = $("whatsappBtn");
    btn.hidden = false;
    btn.href = `https://wa.me/${wa}?text=${encodeURIComponent(buildOrderSummary())}`;
  }
}

function openCart() {
  $("overlay").classList.add("open");
  $("cartDrawer").classList.add("open");
}
function closeOverlays() {
  $("overlay").classList.remove("open");
  $("cartDrawer").classList.remove("open");
  $("quickViewModal").classList.remove("open");
}
function openModal(item) {
  state.activeModalItem = item;
  $("modalImg").src = item.image;
  $("modalImg").alt = item.name;
  $("modalCat").textContent = item.category || "";
  $("modalTitle").textContent = item.name;
  $("modalPrice").textContent = money(item.price);
  $("modalDesc").textContent = item.description || "";
  $("modalAddBtn").disabled = !item.inStock;
  $("modalAddBtn").textContent = item.inStock ? "Add to Cart" : "Sold Out";
  $("overlay").classList.add("open");
  $("quickViewModal").classList.add("open");
}

async function init() {
  const [shopRes, itemsRes] = await Promise.all([
    fetch("resources/shop.json"),
    fetch("resources/items.json"),
  ]);
  state.shop = await shopRes.json();
  state.items = await itemsRes.json();

  try {
    const themesRes = await fetch("resources/themes.json");
    if (themesRes.ok) state.themes = await themesRes.json();
  } catch {
    state.themes = [];
  }
  if (!state.themes.length) {
    state.themes = [{ id: state.shop.defaultTheme || "atelier-minimal", name: "Default", category: "Theme", mode: "light" }];
  }

  renderThemeBar();
  const urlTheme = new URLSearchParams(window.location.search).get("theme");
  const saved = localStorage.getItem("shop_selected_theme");
  const chosen = urlTheme || (state.shop.showThemeSwitcher && saved ? saved : state.shop.defaultTheme);
  setTheme(chosen, false);

  renderShopInfo();
  renderCategories();
  renderProducts();
  renderCart();
}

$("searchInput").addEventListener("input", (e) => {
  state.search = e.target.value;
  renderProducts();
});
$("openCartBtn").addEventListener("click", openCart);
$("closeCartBtn").addEventListener("click", closeOverlays);
$("closeModalBtn").addEventListener("click", closeOverlays);
$("overlay").addEventListener("click", closeOverlays);
$("modalAddBtn").addEventListener("click", () => {
  if (state.activeModalItem) {
    addToCart(state.activeModalItem);
    closeOverlays();
  }
});
$("copyOrderBtn").addEventListener("click", async () => {
  if (!state.cart.length) return;
  try {
    await navigator.clipboard.writeText(buildOrderSummary());
    showToast("Order summary copied!");
  } catch {
    showToast("Copy unavailable in this browser.");
  }
});

init().catch((err) => {
  document.body.innerHTML = `<div style="padding:40px;font-family:sans-serif;">
    <h2>Could not load resources/</h2>
    <p>Serve this folder over HTTP (for example: <code>python3 -m http.server 8000</code>) so the browser can read <code>resources/shop.json</code> and <code>resources/items.json</code>.</p>
    <pre>${err}</pre>
  </div>`;
});
