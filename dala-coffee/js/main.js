/* ===== DALA Coffee — pixel edition ===== */

/* ---------- Palette (mirrors CSS primitives) ---------- */
const PAL = { B: "#000000", W: "#ffffff", U: "#1565c0", C: "#e76e55", G: "#c9c9c9" };

/* ---------- Pixel sprite renderer ---------- */
// rows: array of strings; map: char -> color. Horizontal runs merged into one rect.
function rects(rows, map, ox = 0, oy = 0) {
  let out = "";
  rows.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const ch = row[x];
      const color = map[ch];
      if (!color) { x++; continue; }
      let len = 1;
      while (row[x + len] === ch) len++;
      out += `<rect x="${x + ox}" y="${y + oy}" width="${len}" height="1" fill="${color}"/>`;
      x += len;
    }
  });
  return out;
}
function sprite(rows, map) {
  const w = Math.max(...rows.map((r) => r.length));
  return `<svg class="px" viewBox="0 0 ${w} ${rows.length}" shape-rendering="crispEdges" aria-hidden="true">${rects(rows, map)}</svg>`;
}

const S = {
  hot: [
    ".....WWWWWW.....",
    "....WWWWWWWW....",
    "..WWWWWWWWWWWW..",
    "..GGGGGGGGGGGG..",
    "...WWWWWWWWWW...",
    "...WWWWWWWWWW...",
    "...SSSSSSSSSS...",
    "...SAASSSSAAS...",
    "...SSAAAAAASS...",
    "...SSASAASASS...",
    "...SSASAASASS...",
    "...SSAAAAAASS...",
    "...SAASSSSAAS...",
    "...SSSSSSSSSS...",
    "....WWWWWWWW....",
    "....WWWWWWWW....",
    "....WWWWWWWW....",
    ".....WWWWWW.....",
  ],
  iced: [
    ".........AA.....",
    "........AA......",
    "..WWWWWWAWWWWW..",
    "..WWWWWWWWWWWW..",
    "...GKKKKKKKKG...",
    "...GDDDDDDDDG...",
    "...GDDWWDDDDG...",
    "...GDDWWDDWWG...",
    "...GDDDDDDWWG...",
    "...GSSSSSSSSG...",
    "...GSASASASAG...",
    "...GSSSSSSSSG...",
    "....GDDDDDDG....",
    "....GDDDDDDG....",
    "....GDDDDDDG....",
    ".....GGGGGG.....",
  ],
  piala: [
    "....W...W...W...",
    ".....W...W...W..",
    "....W...W...W...",
    "................",
    ".WWWWWWWWWWWWWW.",
    "WWDDDDDDDDDDDDWW",
    ".WWWWWWWWWWWWWW.",
    ".WSSSSSSSSSSSSW.",
    ".WSASASASASASAW.",
    "..SSSSSSSSSSSS..",
    "...WWWWWWWWWW...",
    ".....WWWWWW.....",
  ],
  baursak: [
    "......OOOO......",
    ".....OHHOOO.....",
    ".....OOOOOO.....",
    "..OOOO.OOOOOO...",
    ".OHHOOOOHHOOOO..",
    ".OOOOOOOOOOOOO..",
    ".OOOOOO.OOOOOO..",
    "WWWWWWWWWWWWWWWW",
    ".WWWWWWWWWWWWWW.",
  ],
  cake: [
    "....R..R..R.....",
    "...RRRRRRRRRR...",
    "...KKKKKKKKKK...",
    "...KKKKKKKKKK...",
    "...KKKKKKKKKK...",
    "...OOOOOOOOOO...",
    "WWWWWWWWWWWWWWWW",
  ],
  samsa: [
    ".......OO.......",
    "......OOOO......",
    ".....OOHOOO.....",
    "....OOOOOOOO....",
    "...OOOHOOOOOO...",
    "..OOOOOOOOHOOO..",
    ".OOOOOOOOOOOOOO.",
    "OOOOOOOOOOOOOOOO",
  ],
  cookie: [
    "....OOOOOO....",
    "..OOOOOOOOOO..",
    ".OOWWOOOOWWOO.",
    "OOWOOWOOWOOWOO",
    "OOWOOOWWOOOWOO",
    "OOOWWOWWOWWOOO",
    "OOOOOOWWOOOOOO",
    ".OOOOOWWOOOOO.",
    "..OOOOOOOOOO..",
    "....OOOOOO....",
  ],
  bag: [
    "...DDDDDDDDDD...",
    "...SSSSSSSSSS...",
    "...SSSSSSSSSS...",
    "...SSWWWWWWSS...",
    "...SSWAWWAWSS...",
    "...SSWAAAAWSS...",
    "...SSWAWWAWSS...",
    "...SSWWWWWWSS...",
    "...SSSSSSSSSS...",
    "...SSSSSSSSSS...",
    "...SSSSSSSSSS...",
  ],
  horn: [
    ".AAAA....AAAA.",
    "A....A..A....A",
    "A.AA.A..A.AA.A",
    "A..A.A..A.A..A",
    ".AA..AAAA..AA.",
    "......AA......",
    "......AA......",
  ],
};

const hotCup = (sleeve = PAL.U, accent = PAL.W) => sprite(S.hot, { W: PAL.W, G: PAL.G, S: sleeve, A: accent });
const icedCup = (drink = PAL.C, sleeve = PAL.U) => sprite(S.iced, { W: PAL.W, G: PAL.G, K: PAL.W, D: drink, S: sleeve, A: PAL.W });
const piala = (tea = PAL.C, band = PAL.U) => sprite(S.piala, { W: PAL.W, D: tea, S: band, A: PAL.W });
const food = (k) => ({
  baursak: () => sprite(S.baursak, { O: PAL.C, H: PAL.W, W: PAL.G }),
  cake: () => sprite(S.cake, { R: PAL.C, K: PAL.W, O: PAL.G, W: PAL.U }),
  samsa: () => sprite(S.samsa, { O: PAL.C, H: PAL.W }),
  cookie: () => sprite(S.cookie, { O: PAL.C, W: PAL.B }),
  bag: (c = PAL.U) => sprite(S.bag, { D: PAL.W, S: c, W: PAL.W, A: PAL.C }),
}[k]);

/* ---------- Ornament tiles → CSS custom properties ---------- */
function hornTile(color) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 8" shape-rendering="crispEdges">${rects(S.horn, { A: color }, 1, 0)}</svg>`;
  return `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
}
const rootStyle = document.documentElement.style;
rootStyle.setProperty("--px-horn-white", hornTile(PAL.W));
rootStyle.setProperty("--px-horn-black", hornTile(PAL.B));
rootStyle.setProperty("--px-horn-coral", hornTile(PAL.C));

/* ---------- Hero pixel scene (64×40) ---------- */
function heroScene() {
  let r = "";
  const px = (x, y, c, w = 1, h = 1) => (r += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`);
  // stars
  [[4,3],[11,7],[19,2],[27,5],[35,3],[57,4],[60,12],[6,13],[15,15],[31,10],[52,17]].forEach(([x,y]) => px(x, y, PAL.W));
  // sun (pixel disc)
  const cx = 48, cy = 11, rad = 6;
  for (let y = -rad; y <= rad; y++) for (let x = -rad; x <= rad; x++) if (x * x + y * y <= rad * rad + 2) px(cx + x, cy + y, PAL.C);
  // mountains
  const peaks = [[0,26],[8,20],[14,24],[22,15],[30,23],[38,17],[46,24],[54,19],[63,25]];
  for (let x = 0; x < 64; x++) {
    let i = 0; while (peaks[i + 1][0] < x) i++;
    const [x0, y0] = peaks[i], [x1, y1] = peaks[i + 1];
    const top = Math.round(y0 + ((y1 - y0) * (x - x0)) / (x1 - x0));
    px(x, top, PAL.W);
    px(x, top + 1, PAL.U, 1, 32 - top);
  }
  // ground
  px(0, 32, PAL.C, 64, 1);
  for (let x = 2; x < 64; x += 6) px(x, 35, PAL.G, 2, 1), px(x + 3, 38, PAL.G, 1, 1);
  // cup
  r += rects(S.hot, { W: PAL.W, G: PAL.G, S: PAL.U, A: PAL.W }, 24, 15);
  // steam
  [[28,13],[29,12],[28,11],[29,10],[35,13],[34,12],[35,11],[34,10]].forEach(([x,y]) => px(x, y, PAL.G));
  return `<svg viewBox="0 0 64 40" preserveAspectRatio="xMidYMid slice" shape-rendering="crispEdges" aria-hidden="true">${r}</svg>`;
}

/* ---------- Data ---------- */
const SEASONAL = [
  { id: "bal-latte", name: "Бал-Латте", kz: "Бал латте · горный мёд", desc: "Эспрессо, молоко и мёд с пасек Алатау, щепотка корицы.", price: 1850, badge: "Жаңа", bg: PAL.U, art: () => hotCup(PAL.C, PAL.B) },
  { id: "sut-shai", name: "Сүт шай латте", kz: "Сүт шай · чай с молоком", desc: "Крепкий чёрный чай по-казахски, топлёное молоко и пенка.", price: 1450, badge: "Хит", bg: PAL.B, art: () => piala(PAL.C, PAL.U) },
  { id: "almaty-raf", name: "Алма-раф со льдом", kz: "Алма · яблоко Апорт", desc: "Сливочный раф с пюре яблока Апорт и карамелью.", price: 1950, badge: "Сезон", bg: PAL.C, art: () => icedCup(PAL.W, PAL.B) },
];

const MENU = {
  "Кофе": [
    { id: "espresso", name: "Эспрессо", kz: "Эспрессо", desc: "Двойной шот бленда «Дала»", price: 750, art: () => hotCup(PAL.B, PAL.W) },
    { id: "cappuccino", name: "Капучино", kz: "Капучино", desc: "Бархатная пенка, средняя обжарка", price: 1250, art: () => hotCup(PAL.U, PAL.W) },
    { id: "flat-white", name: "Флэт уайт", kz: "Флэт уайт", desc: "Двойной ристретто и молоко", price: 1350, art: () => hotCup(PAL.C, PAL.B) },
    { id: "zhent-mocha", name: "Жент-мокко", kz: "Жент · сладость из талкана", desc: "Шоколад, талкан и мёд", price: 1750, art: () => hotCup(PAL.G, PAL.C) },
  ],
  "Холодные": [
    { id: "cold-brew", name: "Колд брю", kz: "Салқын кофе", desc: "18 часов холодной экстракции", price: 1350, art: () => icedCup(PAL.B, PAL.U) },
    { id: "talkan-frappe", name: "Талкан-фраппе", kz: "Талқан фраппе", desc: "Ячмень, карамель, сливки", price: 1890, art: () => icedCup(PAL.G, PAL.C) },
    { id: "oblepikha", name: "Облепиха-тоник", kz: "Шырғанақ", desc: "Эспрессо-тоник с облепихой", price: 1650, art: () => icedCup(PAL.C, PAL.U) },
    { id: "iced-latte", name: "Айс латте", kz: "Мұзды латте", desc: "Классика на любом молоке", price: 1450, art: () => icedCup(PAL.W, PAL.U) },
  ],
  "Чай": [
    { id: "kara-shai", name: "Қара шай", kz: "Чёрный чай в пиале", desc: "Со сливками и курагой", price: 950, art: () => piala(PAL.C, PAL.U) },
    { id: "zhusan", name: "Жусан-чай", kz: "Жусан · полынь степи", desc: "Травяной сбор с горной мятой", price: 1100, art: () => piala(PAL.G, PAL.C) },
    { id: "matcha", name: "Матча с мёдом", kz: "Бал матча", desc: "Церемониальная матча и мёд", price: 1650, art: () => hotCup(PAL.U, PAL.C) },
  ],
  "Выпечка": [
    { id: "baursak", name: "Баурсаки", kz: "Бауырсақ · 5 шт", desc: "Пышные, свежие каждое утро", price: 650, art: food("baursak") },
    { id: "samsa", name: "Самса с сыром", kz: "Сырлы самса", desc: "Слоёное тесто, иримшик", price: 790, art: food("samsa") },
    { id: "cheesecake", name: "Чизкейк вишня", kz: "Шие чизкейк", desc: "С алматинской вишней", price: 1450, art: food("cake") },
    { id: "cookie", name: "Печенье «Мүйіз»", kz: "Печенье с орнаментом", desc: "Песочное, на сливочном масле", price: 550, art: food("cookie") },
  ],
  "Зерно": [
    { id: "bean-dala", name: "Бленд «Дала»", kz: "250 г · шоколад, орех", desc: "Бразилия + Колумбия, средняя обжарка", price: 5900, art: () => food("bag")(PAL.U) },
    { id: "bean-alatau", name: "Моносорт «Алатау»", kz: "250 г · ягоды, жасмин", desc: "Эфиопия Иргачеффе, светлая", price: 7400, art: () => food("bag")(PAL.C) },
  ],
};

const STORES = {
  "Алматы": [
    { name: "DALA Достык", addr: "пр. Достык, 85", hours: "07:00–23:00", tags: ["Drive", "Wi-Fi"] },
    { name: "DALA Арбат", addr: "ул. Жибек Жолы, 50", hours: "08:00–00:00", tags: ["Терраса"] },
    { name: "DALA Медеу", addr: "пр. Аль-Фараби, 77/8", hours: "07:30–22:00", tags: ["Wi-Fi"] },
  ],
  "Астана": [
    { name: "DALA Байтерек", addr: "пр. Нуржол, 14", hours: "07:00–23:00", tags: ["Wi-Fi"] },
    { name: "DALA Хан Шатыр", addr: "пр. Туран, 37", hours: "10:00–22:00", tags: ["ТРЦ"] },
    { name: "DALA Сарыарка", addr: "пр. Сарыарка, 6", hours: "07:00–22:00", tags: ["Drive"] },
  ],
  "Шымкент": [
    { name: "DALA Тауке хан", addr: "пр. Тауке хана, 31", hours: "07:30–23:00", tags: ["Wi-Fi"] },
    { name: "DALA Кайтпас", addr: "ул. Байтурсынова, 12", hours: "08:00–22:00", tags: ["Терраса"] },
  ],
};

/* ---------- Helpers ---------- */
const $ = (s, el = document) => el.querySelector(s);
const fmt = (n) => n.toLocaleString("ru-RU").replace(/\s/g, " ") + " ₸";
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

let toastTimer;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2400);
}

/* ---------- Render ---------- */
$("#heroCup").innerHTML = heroScene();

const ALL = {};
SEASONAL.forEach((p) => (ALL[p.id] = p));
Object.values(MENU).flat().forEach((p) => (ALL[p.id] = p));

function renderSeasonal() {
$("#seasonalGrid").innerHTML = SEASONAL.map((p) => `
  <article class="feature">
    <div class="feature__art" style="background:${p.bg}">
      <span class="feature__badge">${esc(p.badge)}</span>
      ${p.art()}
    </div>
    <div class="feature__body">
      <h3>${esc(p.name)}</h3>
      <div class="feature__kz">${esc(p.kz)}</div>
      <p>${esc(p.desc)}</p>
      <div class="feature__foot">
        <span class="price">${fmt(p.price)}</span>
        <button class="btn btn--primary btn--sm" data-add="${p.id}" aria-label="Добавить ${esc(p.name)} в заказ">В заказ</button>
      </div>
    </div>
  </article>`).join("");
}
renderSeasonal();

/* Accessible tabs: roving tabindex + arrow keys / Home / End */
function makeTabs(listEl, panelEl, keys, render, idPrefix) {
  listEl.setAttribute("role", "tablist");
  panelEl.setAttribute("role", "tabpanel");
  let current = keys[0];
  const select = (key, focus) => {
    current = key;
    listEl.innerHTML = keys.map((k, i) => {
      const on = k === key;
      return `<button class="tab ${on ? "is-active" : ""}" role="tab" id="${idPrefix}-${i}" aria-selected="${on}" aria-controls="${panelEl.id}" tabindex="${on ? 0 : -1}" data-key="${esc(k)}">${esc(k)}</button>`;
    }).join("");
    panelEl.setAttribute("aria-labelledby", `${idPrefix}-${keys.indexOf(key)}`);
    render(key);
    if (focus) listEl.querySelector('[aria-selected="true"]').focus();
  };
  listEl.addEventListener("click", (e) => {
    const b = e.target.closest("[data-key]");
    if (b) select(b.dataset.key, true);
  });
  listEl.addEventListener("keydown", (e) => {
    const i = keys.indexOf(current);
    const map = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: keys.length - 1 };
    if (!(e.key in map)) return;
    e.preventDefault();
    select(keys[(map[e.key] + keys.length) % keys.length], true);
  });
  select(current, false);
  return { refresh: () => select(current, false) };
}

const menuTabs = makeTabs($("#tabs"), $("#menuGrid"), Object.keys(MENU), (cat) => {
  const items = MENU[cat] || [];
  $("#menuGrid").innerHTML = items.length
    ? items.map((p, i) => `
      <article class="item" style="animation-delay:${i * 60}ms">
        <div class="item__circle">${p.art()}</div>
        <h3>${esc(p.name)}</h3>
        <div class="item__kz">${esc(p.kz)}</div>
        <p>${esc(p.desc)}</p>
        <div class="item__foot">
          <span class="price">${fmt(p.price)}</span>
          <button class="add" aria-label="Добавить ${esc(p.name)} в заказ" data-add="${p.id}">+</button>
        </div>
      </article>`).join("")
    : `<p class="menu-empty">В этой категории пока пусто. Загляните позже.</p>`;
}, "menu-tab");

makeTabs($("#cityTabs"), $("#storesList"), Object.keys(STORES), (city) => {
  $("#storesList").innerHTML = STORES[city].map((s, i) => `
    <div class="store" style="animation-delay:${i * 70}ms">
      <h3>${esc(s.name)}</h3>
      <p><svg><use href="#pin"/></svg>${esc(city)}, ${esc(s.addr)}</p>
      <div class="store__meta"><span class="open">Ашық ${esc(s.hours)}</span>
        <span class="tags">${s.tags.map((t) => `<span>${esc(t)}</span>`).join("")}</span></div>
    </div>`).join("");
}, "city-tab");

/* ---------- Cart ---------- */
let cart = {};
try { cart = JSON.parse(localStorage.getItem("dala-cart")) || {}; } catch { cart = {}; }
// drop entries from older versions whose ids are not API slugs
Object.keys(cart).forEach((id) => { if (!/^[a-z0-9-]{1,60}$/.test(id)) delete cart[id]; });
const saveCart = () => { try { localStorage.setItem("dala-cart", JSON.stringify(cart)); } catch {} };
const cartTotal = () => Object.values(cart).reduce((s, v) => s + v.qty * v.price, 0);

function addToCart(id, name, price) {
  if (!cart[id]) cart[id] = { name, price, qty: 0 };
  cart[id].qty = Math.min(cart[id].qty + 1, 99);
  saveCart();
  renderCart();
  const c = $("#cartCount");
  c.classList.remove("bump"); void c.offsetWidth; c.classList.add("bump");
}

function renderCart() {
  const lines = Object.entries(cart).filter(([, v]) => v.qty > 0);
  const count = lines.reduce((s, [, v]) => s + v.qty, 0);
  const total = cartTotal();
  $("#cartCount").textContent = count > 99 ? "99+" : count;
  $("#cartBtn").setAttribute("aria-label", `Открыть корзину, товаров: ${count}`);
  $("#cartTotal").textContent = fmt(total);
  $("#cartStars").textContent = Math.floor(total / 500);
  const btn = $("#checkout");
  btn.disabled = !lines.length;
  btn.classList.remove("is-error");
  btn.textContent = lines.length ? "Оформить заказ" : "Корзина пуста";
  $("#cartItems").innerHTML = lines.length
    ? lines.map(([id, v]) => `
      <div class="line">
        <div class="line__info"><b title="${esc(v.name)}">${esc(v.name)}</b><span>${fmt(v.price)}</span></div>
        <div class="qty">
          <button data-dec="${esc(id)}" aria-label="Убрать одну: ${esc(v.name)}">−</button>
          <b aria-label="Количество">${v.qty}</b>
          <button data-inc="${esc(id)}" aria-label="Добавить ещё: ${esc(v.name)}">+</button>
        </div>
      </div>`).join("")
    : `<div class="empty"><svg><use href="#shanyrak"/></svg>Корзина пока пуста.<br>Добавьте что-нибудь вкусное!</div>`;
}
renderCart();

document.addEventListener("click", (e) => {
  const add = e.target.closest("[data-add]");
  if (add) {
    const p = ALL[add.dataset.add];
    addToCart(p.id, p.name, p.price);
    toast(`${p.name} — в заказе`);
    return;
  }
  const gift = e.target.closest("[data-gift]");
  if (gift) {
    const [slug, name, price] = gift.dataset.gift.split("|");
    addToCart(slug, name, +price);
  }
  const t = e.target.closest("[data-toast]");
  if (t) toast(t.dataset.toast);

  const inc = e.target.closest("[data-inc]");
  const dec = e.target.closest("[data-dec]");
  if (inc && cart[inc.dataset.inc]) { cart[inc.dataset.inc].qty = Math.min(cart[inc.dataset.inc].qty + 1, 99); saveCart(); renderCart(); }
  if (dec && cart[dec.dataset.dec]) {
    const id = dec.dataset.dec;
    cart[id].qty--;
    if (cart[id].qty <= 0) delete cart[id];
    saveCart(); renderCart();
    $("#drawerClose").focus();
  }
});

/* Drawer: focus moves in, is trapped, and returns to the trigger */
const drawer = $("#drawer");
let lastFocus = null;
function openCart() {
  lastFocus = document.activeElement;
  document.body.classList.add("cart-open");
  setTimeout(() => $("#drawerClose").focus(), 50);
}
function closeCart() {
  if (!document.body.classList.contains("cart-open")) return;
  document.body.classList.remove("cart-open");
  (lastFocus || $("#cartBtn")).focus();
}
$("#cartBtn").addEventListener("click", openCart);
$("#drawerClose").addEventListener("click", closeCart);
$("#overlay").addEventListener("click", closeCart);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { closeCart(); closeNav(); }
  if (e.key === "Tab" && document.body.classList.contains("cart-open")) {
    const f = [...drawer.querySelectorAll("button:not([disabled])")];
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
});

/* Checkout: disabled → loading → success | error (via API when the backend is up) */
$("#checkout").addEventListener("click", async (e) => {
  const btn = e.currentTarget;
  if (btn.disabled) return;
  const stars = Math.floor(cartTotal() / 500);
  btn.classList.remove("is-error");
  btn.classList.add("is-loading");
  btn.setAttribute("aria-busy", "true");
  btn.textContent = "Оформляем";
  try {
    let message;
    if (apiOnline) {
      const items = Object.entries(cart).map(([id, v]) => ({ product_slug: id, quantity: v.qty }));
      const order = await api("/orders", { method: "POST", body: JSON.stringify({ items, payment_method: "kaspi" }) });
      message = `Рахмет! Заказ №${order.id} оплачен: ${fmt(order.total)}` +
        (order.stars_earned ? `, +${order.stars_earned} жұлдыз` : "") +
        (currentUser ? "" : ". Войдите, чтобы копить жұлдыз");
      if (currentUser) refreshUser();
    } else {
      await new Promise((r) => setTimeout(r, 900));
      message = `Рахмет! Заказ принят (демо). +${stars} жұлдыз`;
    }
    btn.classList.remove("is-loading");
    cart = {}; saveCart(); renderCart(); closeCart();
    toast(message);
  } catch (error) {
    btn.classList.remove("is-loading");
    btn.classList.add("is-error");
    btn.textContent = "Повторить";
    toast(error.message || "Не удалось оформить заказ");
  } finally {
    btn.removeAttribute("aria-busy");
  }
});

/* ---------- Mobile nav ---------- */
const nav = $("#nav"), burger = $("#burger");
function closeNav() { nav.classList.remove("is-open"); burger.setAttribute("aria-expanded", "false"); }
burger.addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  burger.setAttribute("aria-expanded", String(open));
  if (open) nav.querySelector("a").focus();
});
nav.addEventListener("click", (e) => e.target.closest("a") && closeNav());

/* ---------- Subscribe: validation with error state ---------- */
const email = $("#joinEmail"), err = $("#joinError");
$("#joinForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const v = email.value.trim();
  const msg = !v ? "Введите e-mail, чтобы подписаться." : !email.checkValidity() ? "Проверьте e-mail: пример — you@mail.kz" : "";
  err.textContent = msg;
  email.setAttribute("aria-invalid", msg ? "true" : "false");
  if (msg) { email.focus(); return; }
  if (apiOnline) {
    try {
      await api("/subscriptions", { method: "POST", body: JSON.stringify({ email: v }) });
    } catch (error) {
      err.textContent = error.message;
      email.setAttribute("aria-invalid", "true");
      email.focus();
      return;
    }
  }
  e.target.reset();
  toast("Қош келдіңіз! Вы подписаны на новости DALA");
});
email.addEventListener("input", () => {
  if (email.getAttribute("aria-invalid") === "true" && email.checkValidity()) {
    err.textContent = ""; email.setAttribute("aria-invalid", "false");
  }
});

let refreshMap = () => {};

/* =========================================================
   Steppe map — interactive menu navigation
   ========================================================= */
const MAP_SPRITES = {
  yurt: [
    ".....WWWW.....",
    "...WWWCCWWW...",
    "..WWWWWWWWWW..",
    ".WCWCWCWCWCWC.",
    ".WWWWWWWWWWWW.",
    ".WWWWWBBWWWWW.",
    ".WWWWWBBWWWWW.",
    ".WWWWWBBWWWWW.",
  ],
  cafe: [
    "....CCCCCC....",
    "...CCCCCCCC...",
    "..CCCCCCCCCC..",
    ".CCCCCCCCCCCC.",
    "..WWWWWWWWWW..",
    "..WUUWWWWUUW..",
    "..WUUWWWWUUW..",
    "..WWWWBBWWWW..",
    "..WWWWBBWWWW..",
  ],
  bakery: [
    "..........G...",
    ".........G....",
    ".........WW...",
    "...UUUUUUWWU..",
    "..UUUUUUUUUUU.",
    ".UUUUUUUUUUUUU",
    "..WWWWWWWWWWW.",
    "..WCCCWWWBBWW.",
    "..WCCCWWWBBWW.",
    "..WWWWWWWBBWW.",
  ],
  barn: [
    "......CC......",
    "....CCCCCC....",
    "..CCCCCCCCCC..",
    "CCCCCCCCCCCCCC",
    ".CWWWWWWWWWWC.",
    ".CWCWWWWWWCWC.",
    ".CWWCWWWWCWWC.",
    ".CWWWCWWCWWWC.",
    ".CWWWWCCWWWWC.",
  ],
  peak: [
    "......W......",
    ".....WWW.....",
    "....WWUWW....",
    "...UUUUUUU...",
    "..UUUUUUUUU..",
    ".UUUUUUUUUUU.",
    "UUUUUUUUUUUUU",
  ],
  marker: [
    "CCCCCCC",
    "CWWWWWC",
    ".CWWWC.",
    "..CWC..",
    "...C...",
  ],
};
const MAP_MAP = { W: PAL.W, C: PAL.C, U: PAL.U, B: PAL.B, G: PAL.G };

// x,y = location centre in map units (100×60)
const LOCATIONS = [
  { key: "Чай", label: "Юрта", kz: "Киіз үй · чай", sprite: "yurt", x: 18, y: 20, lore: "Под шаңыраком всегда горячий самовар. Чай наливают по-казахски: в пиалу, понемногу, с уважением к гостю." },
  { key: "Холодные", label: "Горы", kz: "Алатау · холодные", sprite: "peak", x: 80, y: 9, lore: "Ледники Алатау подсказали рецепты: колд брю, фраппе и тоники со льдом." },
  { key: "Кофе", label: "Кофейня", kz: "Кофехана · кофе", sprite: "cafe", x: 48, y: 30, lore: "Сердце степи. Здесь эспрессо из бленда «Дала» обжарки в Алматы." },
  { key: "Выпечка", label: "Пекарня", kz: "Наубайхана · выпечка", sprite: "bakery", x: 20, y: 46, lore: "С рассвета печём баурсаки и самсу по бабушкиному рецепту." },
  { key: "Зерно", label: "Амбар", kz: "Қойма · зерно", sprite: "barn", x: 80, y: 46, lore: "Мешки с зерном для дома: заберите кусочек DALA с собой." },
];
// spatial neighbours for arrow keys
const NEIGHBOURS = {
  "Чай": { ArrowRight: "Кофе", ArrowDown: "Выпечка" },
  "Холодные": { ArrowLeft: "Кофе", ArrowDown: "Зерно" },
  "Кофе": { ArrowLeft: "Чай", ArrowRight: "Холодные", ArrowUp: "Холодные", ArrowDown: "Выпечка" },
  "Выпечка": { ArrowUp: "Чай", ArrowRight: "Зерно" },
  "Зерно": { ArrowUp: "Холодные", ArrowLeft: "Выпечка" },
};

function mapScene() {
  const W = 100, H = 60;
  let r = "";
  const px = (x, y, c, w = 1, h = 1) => (r += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`);
  // deterministic grass dots
  let seed = 7;
  const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
  for (let i = 0; i < 140; i++) px(Math.floor(rnd() * W), Math.floor(rnd() * H), PAL.G);
  // mountain range top-right
  [[64,6],[72,3],[86,4],[94,7]].forEach(([x, y]) => (r += rects(MAP_SPRITES.peak, MAP_MAP, x - 6, y)));
  // river (meanders from the mountains southward)
  let rx = 66;
  for (let y = 10; y < H; y++) {
    rx += Math.round(Math.sin(y / 5) * 1);
    px(rx, y, PAL.U, 3, 1);
  }
  // dashed paths from the café to each location
  const cafe = LOCATIONS.find((l) => l.key === "Кофе");
  LOCATIONS.filter((l) => l !== cafe).forEach((l) => {
    const steps = Math.max(Math.abs(l.x - cafe.x), Math.abs(l.y - cafe.y));
    for (let i = 0; i <= steps; i += 2) {
      const x = Math.round(cafe.x + ((l.x - cafe.x) * i) / steps);
      const y = Math.round(cafe.y + ((l.y - cafe.y) * i) / steps);
      px(x, y, PAL.C);
    }
  });
  // buildings (drawn on top of paths)
  LOCATIONS.forEach((l) => {
    if (l.sprite === "peak") return;
    const rows = MAP_SPRITES[l.sprite];
    r += rects(rows, MAP_MAP, Math.round(l.x - rows[0].length / 2), Math.round(l.y - rows.length / 2));
  });
  // sun
  for (let y = -3; y <= 3; y++) for (let x = -3; x <= 3; x++) if (x * x + y * y <= 10) px(8 + x, 6 + y, PAL.C);
  // compass
  px(93, 52, PAL.W, 1, 5); px(91, 54, PAL.W, 5, 1); px(93, 51, PAL.C);
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" shape-rendering="crispEdges">${r}</svg>`;
}

const mapSpots = $("#mapSpots");
if (mapSpots) {
  $("#mapCanvas").innerHTML = mapScene();
  $("#mapMarker").innerHTML = sprite(MAP_SPRITES.marker, MAP_MAP);

  mapSpots.innerHTML = LOCATIONS.map((l) => `
    <button class="spot" type="button" data-loc="${esc(l.key)}" aria-pressed="false" tabindex="-1"
      style="left:${l.x}%;top:${(l.y / 60) * 100}%"
      aria-label="${esc(l.label)}: ${esc(l.key)}, позиций ${(MENU[l.key] || []).length}">
      <span class="spot__label">${esc(l.label)}</span>
    </button>`).join("");

  let currentLoc = "Кофе";
  refreshMap = () => selectLoc(currentLoc, false);
  const spotEl = (key) => mapSpots.querySelector(`[data-loc="${key}"]`);

  function selectLoc(key, focus) {
    const loc = LOCATIONS.find((l) => l.key === key);
    if (!loc) return;
    currentLoc = key;
    mapSpots.querySelectorAll(".spot").forEach((b) => {
      const on = b.dataset.loc === key;
      b.setAttribute("aria-pressed", String(on));
      b.tabIndex = on ? 0 : -1;
    });
    if (focus) spotEl(key).focus();
    const m = $("#mapMarker");
    m.style.left = loc.x + "%";
    m.style.top = ((loc.y - 7) / 60) * 100 + "%";

    const items = MENU[key] || [];
    $("#mapPanel").innerHTML = `
      <div class="panel__head">
        ${sprite(MAP_SPRITES[loc.sprite], MAP_MAP)}
        <div><h3>${esc(loc.label)}</h3><div class="panel__kz">${esc(loc.kz)}</div></div>
      </div>
      <p class="panel__lore">${esc(loc.lore)}</p>
      ${items.length ? `<ul class="panel__list">${items.map((p) => `
        <li class="panel__item">
          ${p.art()}
          <div class="panel__name">${esc(p.name)}<small>${fmt(p.price)}</small></div>
          <button class="add" data-add="${p.id}" aria-label="Добавить ${esc(p.name)} в заказ">+</button>
        </li>`).join("")}</ul>
      <div class="panel__count">${items.length} поз. · локация ${LOCATIONS.indexOf(loc) + 1} из ${LOCATIONS.length}</div>`
      : `<p class="panel__empty">Здесь пока пусто — караван ещё в пути.</p>`}`;
  }

  mapSpots.addEventListener("click", (e) => {
    const b = e.target.closest("[data-loc]");
    if (b) selectLoc(b.dataset.loc, true);
  });
  mapSpots.addEventListener("keydown", (e) => {
    let next = NEIGHBOURS[currentLoc][e.key];
    if (e.key === "Home") next = LOCATIONS[0].key;
    if (e.key === "End") next = LOCATIONS[LOCATIONS.length - 1].key;
    if (!next) return;
    e.preventDefault();
    selectLoc(next, true);
  });
  selectLoc(currentLoc, false);
}

/* =========================================================
   Backend API (FastAPI). When the page is served by the backend, prices and
   availability come from the database and checkout/newsletter go to the API.
   Opened as a plain file, the site keeps working in demo mode.
   ========================================================= */
const API_BASE = "/api";
let apiOnline = false;
let authToken = null;
try { authToken = localStorage.getItem("dala-token"); } catch {}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const sentToken = authToken;
  if (sentToken) headers.Authorization = `Bearer ${sentToken}`;
  const response = await fetch(API_BASE + path, { ...options, headers });
  let data = null;
  try { data = await response.json(); } catch {}
  if (response.status === 401 && sentToken) {
    // token expired or revoked: drop the session and let the user sign in again
    clearSession();
    toast("Сессия истекла — войдите снова");
  }
  if (!response.ok) {
    const error = new Error((data && data.detail) || `Ошибка сервера (${response.status})`);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

async function syncCatalog() {
  if (location.protocol === "file:") return;
  try {
    const products = await api("/products?limit=200");
    const bySlug = Object.fromEntries(products.map((p) => [p.slug, p]));
    const apply = (item) => {
      const p = bySlug[item.id];
      if (p) { item.price = p.price; item.name = p.name; }
      return Boolean(p);
    };
    SEASONAL.splice(0, SEASONAL.length, ...SEASONAL.filter(apply));
    Object.keys(MENU).forEach((cat) => { MENU[cat] = MENU[cat].filter(apply); });
    apiOnline = true;
    renderSeasonal();
    menuTabs.refresh();
    refreshMap();
  } catch {
    apiOnline = false;
  }
}
syncCatalog();

/* =========================================================
   Accounts: sign in / sign up with JWT
   - POST /api/auth/login | /api/auth/register → { access_token, user }
   - the token is kept in localStorage and sent as "Authorization: Bearer …"
   - on load the session is restored via GET /api/users/me
   - the token's exp claim schedules an automatic sign-out
   ========================================================= */
let currentUser = null;
let expiryTimer = null;
const REWARD_TIERS = [25, 100, 200, 400];

function tokenExpiry(token) {
  try {
    const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    return typeof payload.exp === "number" ? payload.exp * 1000 : null;
  } catch { return null; }
}

function scheduleExpiry(token) {
  clearTimeout(expiryTimer);
  const exp = tokenExpiry(token);
  if (!exp) return;
  const ms = exp - Date.now();
  if (ms <= 0) { clearSession(); return; }
  expiryTimer = setTimeout(() => { clearSession(); toast("Сессия истекла — войдите снова"); }, Math.min(ms, 2 ** 31 - 1));
}

function setSession(token, user) {
  authToken = token;
  try { localStorage.setItem("dala-token", token); } catch {}
  scheduleExpiry(token);
  setUser(user);
}

function clearSession() {
  authToken = null;
  clearTimeout(expiryTimer);
  try { localStorage.removeItem("dala-token"); } catch {}
  setUser(null);
  const acc = $("#accountModal");
  if (acc.open) acc.close();
}

function setUser(user) {
  currentUser = user;
  document.querySelectorAll(".guest-only").forEach((el) => (el.hidden = Boolean(user)));
  document.querySelectorAll(".member-only").forEach((el) => (el.hidden = !user));
  $("#userDot").hidden = !user;
  $("#userBtn").setAttribute("aria-label", user ? `Аккаунт: ${user.full_name}, ${user.stars} жұлдыз` : "Войти в аккаунт");
  if (user) {
    $("#headerStars").textContent = user.stars;
    $("#headerName").textContent = user.full_name.split(" ")[0];
    $("#accountBtn").setAttribute("aria-label", `Аккаунт: ${user.full_name}, ${user.stars} жұлдыз`);
  }
}

async function restoreSession() {
  if (!authToken || location.protocol === "file:") { if (authToken) clearSession(); return; }
  const exp = tokenExpiry(authToken);
  if (exp && exp <= Date.now()) { clearSession(); return; }
  try {
    setUser(await api("/users/me"));
    scheduleExpiry(authToken);
  } catch (error) {
    if (error.status !== 401) setUser(null); // server down: stay signed out in the UI, keep the token
  }
}

async function refreshUser() {
  try { setUser(await api("/users/me")); } catch {}
}

/* ---------- Auth dialog ---------- */
const authModal = $("#authModal");
let authReturnFocus = null;

function switchAuthTab(mode, focus = true) {
  const login = mode === "login";
  $("#tabLogin").classList.toggle("is-active", login);
  $("#tabRegister").classList.toggle("is-active", !login);
  $("#tabLogin").setAttribute("aria-selected", String(login));
  $("#tabRegister").setAttribute("aria-selected", String(!login));
  $("#tabLogin").tabIndex = login ? 0 : -1;
  $("#tabRegister").tabIndex = login ? -1 : 0;
  $("#loginForm").hidden = !login;
  $("#registerForm").hidden = login;
  $("#authTitle").textContent = login ? "Вход" : "Регистрация";
  if (focus) (login ? $("#loginEmail") : $("#regName")).focus();
}

function openAuth(mode = "login") {
  if (location.protocol === "file:") {
    toast("Вход работает, когда сайт открыт через сервер: uvicorn app.main:app");
    return;
  }
  authReturnFocus = document.activeElement;
  closeNav();
  ["loginError", "registerError"].forEach((id) => ($("#" + id).textContent = ""));
  authModal.querySelectorAll("input").forEach((i) => i.removeAttribute("aria-invalid"));
  authModal.showModal();
  switchAuthTab(mode);
}

function closeModal(modal) {
  if (modal.open) modal.close();
}
[authModal, $("#accountModal")].forEach((modal) => {
  modal.addEventListener("close", () => {
    // the trigger may be hidden now (e.g. "Войти" after signing in): fall back to a visible control
    const candidates = [authReturnFocus, $("#accountBtn"), $("#userBtn"), $("#cartBtn")];
    const target = candidates.find((el) => el && el.isConnected && el.offsetParent !== null);
    if (target) target.focus();
  });
  modal.addEventListener("click", (e) => {
    if (e.target.closest("[data-close]")) closeModal(modal);
    if (e.target === modal) closeModal(modal); // click on the backdrop
  });
});

document.addEventListener("click", (e) => {
  const trigger = e.target.closest("[data-auth]");
  if (trigger) openAuth(trigger.dataset.auth);
  const sw = e.target.closest("[data-switch]");
  if (sw) switchAuthTab(sw.dataset.switch);
});
$("#userBtn").addEventListener("click", () => (currentUser ? openAccount() : openAuth("login")));
$("#accountBtn").addEventListener("click", openAccount);
$("#tabLogin").addEventListener("click", () => switchAuthTab("login"));
$("#tabRegister").addEventListener("click", () => switchAuthTab("register"));
authModal.querySelector(".modal__tabs").addEventListener("keydown", (e) => {
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
  e.preventDefault();
  const toRegister = $("#tabLogin").getAttribute("aria-selected") === "true";
  switchAuthTab(e.key === "Home" ? "login" : e.key === "End" ? "register" : toRegister ? "register" : "login", false);
  (toRegister || e.key === "End" ? $("#tabRegister") : $("#tabLogin")).focus();
});

function showFieldErrors(form, errorEl, message, fields = []) {
  errorEl.textContent = message;
  form.querySelectorAll("input").forEach((input) => {
    const bad = fields.includes(input.name);
    input.setAttribute("aria-invalid", bad ? "true" : "false");
  });
  const first = form.querySelector('input[aria-invalid="true"]') || form.querySelector("input");
  first.focus();
}

function setFormBusy(form, busy, label) {
  const btn = form.querySelector('button[type="submit"]');
  form.querySelectorAll("input").forEach((i) => (i.disabled = busy));
  btn.classList.toggle("is-loading", busy);
  if (busy) { btn.dataset.label = btn.textContent; btn.textContent = label; btn.setAttribute("aria-busy", "true"); }
  else { btn.textContent = btn.dataset.label || btn.textContent; btn.removeAttribute("aria-busy"); }
}

function localCheck(form) {
  const missing = [...form.querySelectorAll("input")].filter((i) => !i.checkValidity()).map((i) => i.name);
  if (!missing.length) return null;
  const labels = { email: "e-mail", password: "пароль (от 8 символов)", full_name: "имя" };
  return { fields: missing, message: "Проверьте: " + missing.map((m) => labels[m] || m).join(", ") };
}

const FIELD_FROM_SERVER = { email: "email", password: "password", full_name: "full_name" };
function serverErrorToForm(error) {
  if (error.status === 422 && error.data?.errors) {
    const fields = error.data.errors.map((e) => FIELD_FROM_SERVER[e.field]).filter(Boolean);
    return { message: "Проверьте введённые данные", fields };
  }
  if (error.status === 429) {
    const minutes = Math.ceil((error.data?.retry_after || 900) / 60);
    return { message: `Слишком много попыток. Попробуйте через ${minutes} мин.`, fields: [] };
  }
  return { message: error.message || "Не удалось связаться с сервером", fields: error.status === 401 ? ["email", "password"] : [] };
}

async function submitAuth(e, path, payload, errorEl, busyLabel, greeting) {
  e.preventDefault();
  const form = e.currentTarget;
  const invalid = localCheck(form);
  if (invalid) { showFieldErrors(form, errorEl, invalid.message, invalid.fields); return; }
  setFormBusy(form, true, busyLabel);
  try {
    const data = await api(path, { method: "POST", body: JSON.stringify(payload()) });
    setFormBusy(form, false);
    form.reset();
    setSession(data.access_token, data.user);
    closeModal(authModal);
    toast(greeting(data.user));
  } catch (error) {
    setFormBusy(form, false);
    const { message, fields } = serverErrorToForm(error);
    showFieldErrors(form, errorEl, message, fields);
  }
}

$("#loginForm").addEventListener("submit", (e) =>
  submitAuth(e, "/auth/login",
    () => ({ email: $("#loginEmail").value.trim(), password: $("#loginPassword").value }),
    $("#loginError"), "Входим",
    (u) => `Қош келдіңіз, ${u.full_name}! У вас ${u.stars} жұлдыз`));

$("#registerForm").addEventListener("submit", (e) =>
  submitAuth(e, "/auth/register",
    () => ({ full_name: $("#regName").value.trim(), email: $("#regEmail").value.trim(), password: $("#regPassword").value }),
    $("#registerError"), "Создаём",
    (u) => `Аккаунт создан. Сәлем, ${u.full_name}!`));

authModal.querySelectorAll("input").forEach((input) =>
  input.addEventListener("input", () => {
    if (input.getAttribute("aria-invalid") === "true" && input.checkValidity()) input.setAttribute("aria-invalid", "false");
  }));

/* ---------- Account dialog ---------- */
const STATUS_LABEL = { PAID: "Оплачен", CANCELLED: "Отменён", FAILED: "Не оплачен", PENDING: "В обработке" };
const fmtDate = (iso) => {
  const d = new Date(iso.endsWith("Z") ? iso : iso + "Z");
  return isNaN(d) ? "" : d.toLocaleString("ru-RU", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
};

function renderStars(user) {
  $("#accountTitle").textContent = `Сәлем, ${user.full_name}!`;
  $("#accStars").textContent = user.stars;
  $("#accEmail").textContent = user.email;
  const next = REWARD_TIERS.find((t) => t > user.stars);
  const prev = [...REWARD_TIERS].reverse().find((t) => t <= user.stars) || 0;
  $("#accNext").textContent = next ? `До награды «${next}»: ещё ${next - user.stars}` : "Доступны все награды!";
  $("#accBar").style.width = next ? `${Math.round(((user.stars - prev) / (next - prev)) * 100)}%` : "100%";
}

async function loadAccountLists() {
  const ordersEl = $("#accOrders"), notesEl = $("#accNotes");
  ordersEl.innerHTML = notesEl.innerHTML = `<li class="acc-empty">Загрузка…</li>`;
  try {
    const [orders, notes] = await Promise.all([api("/orders"), api("/users/me/notifications")]);
    ordersEl.innerHTML = orders.length
      ? orders.map((o) => `
        <li>
          <div class="acc-order">
            <b>№${o.id} · ${fmt(o.total)}</b>
            <span>${esc(fmtDate(o.created_at))} · ${o.items.reduce((n, i) => n + i.quantity, 0)} поз.${o.stars_earned ? ` · +${o.stars_earned} жұлдыз` : ""}</span>
          </div>
          <div class="acc-actions">
            <span class="status status--${esc(o.status)}">${esc(STATUS_LABEL[o.status] || o.status)}</span>
            ${o.status === "PAID" ? `<button class="btn btn--ghost btn--sm" type="button" data-cancel="${o.id}" aria-label="Отменить заказ №${o.id}">Отменить</button>` : ""}
          </div>
        </li>`).join("")
      : `<li class="acc-empty">Заказов пока нет — самое время для Бал-Латте</li>`;
    notesEl.innerHTML = notes.length
      ? notes.slice(0, 10).map((n) => `<li><span>${esc(n.message)}</span><span class="acc-order"><span>${esc(fmtDate(n.created_at))}</span></span></li>`).join("")
      : `<li class="acc-empty">Уведомлений нет</li>`;
  } catch (error) {
    ordersEl.innerHTML = `<li class="acc-empty">Не удалось загрузить: ${esc(error.message)}</li>`;
    notesEl.innerHTML = "";
  }
}

async function openAccount() {
  if (!currentUser) { openAuth("login"); return; }
  authReturnFocus = document.activeElement;
  closeNav();
  renderStars(currentUser);
  $("#accountModal").showModal();
  $("#accountModal").querySelector("[data-close]").focus();
  await refreshUser();
  if (currentUser) { renderStars(currentUser); loadAccountLists(); }
}

$("#accOrders").addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-cancel]");
  if (!btn) return;
  if (!confirm(`Отменить заказ №${btn.dataset.cancel}? Деньги вернутся на счёт, звёзды за заказ спишутся.`)) return;
  btn.disabled = true;
  btn.classList.add("is-loading");
  try {
    await api(`/orders/${btn.dataset.cancel}/cancel`, { method: "POST" });
    toast(`Заказ №${btn.dataset.cancel} отменён`);
    await refreshUser();
    if (currentUser) renderStars(currentUser);
    loadAccountLists();
  } catch (error) {
    btn.disabled = false;
    btn.classList.remove("is-loading");
    btn.classList.add("is-error");
    toast(error.message);
  }
});

$("#logoutBtn").addEventListener("click", () => {
  clearSession();
  toast("Вы вышли из аккаунта");
});

setUser(null);
restoreSession();
