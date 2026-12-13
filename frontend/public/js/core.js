// 岚坊 AI+ 前端核心：状态、API、图标、通用交互与路由工具。
export const state = {
  meta: null,
  cases: [],
  history: [],
  health: null,
  providerReady: false,
};

// 计费状态：额度、套餐与消耗规则，由 /api/billing 下发。
export const billing = { account: null, plans: [], packs: [], costs: {}, loaded: false };

const CLIENT_KEY = "lanfang_client";
export const clientId = (() => {
  try {
    let id = localStorage.getItem(CLIENT_KEY);
    if (!id) {
      id = "c-" + Math.random().toString(36).slice(2, 10);
      localStorage.setItem(CLIENT_KEY, id);
    }
    return id;
  } catch (error) {
    return "guest";
  }
})();

const ICONS = {
  home: '<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-5v-6H10v6H5a1 1 0 0 1-1-1z"/>',
  wall: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v6M15 10v10M3 16h18"/>',
  print: '<path d="M7 8V3h10v5"/><rect x="4" y="8" width="16" height="9" rx="2"/><path d="M7 14h10v7H7z"/>',
  brand: '<circle cx="12" cy="12" r="8"/><path d="M8 12h8M12 8v8"/>',
  booth: '<path d="M3 20h18M5 20V9l7-5 7 5v11M9 20v-6h6v6"/>',
  sign: '<path d="M4 5h16v6H4z"/><path d="M12 11v9M8 20h8"/>',
  event: '<path d="M4 20V8l8-4 8 4v12"/><path d="M8 20v-7h8v7M4 20h16"/>',
  pack: '<path d="M4 8l8-4 8 4v8l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8"/>',
  shop: '<path d="M4 9h16v11H4z"/><path d="M3 9l2-5h14l2 5M9 20v-6h6v6"/>',
  vector: '<path d="M5 19 19 5"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="5" r="2"/><path d="M9 5h6M5 9v6"/>',
  tools: '<path d="M14 6a4 4 0 0 0-5 5l-5 5 2 2 5-5a4 4 0 0 0 5-5l-2 2-2-2z"/>',
  upscale: '<path d="M4 14v5h5M20 10V5h-5M4 19l6-6M20 5l-6 6"/>',
  store: '<path d="M3 10h18v10H3z"/><path d="M5 10V6h14v4M8 20v-5h8v5"/>',
  geo: '<circle cx="11" cy="11" r="6"/><path d="m16 16 4 4M9 11h4M11 9v4"/>',
  cube: '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/>',
  video: '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/>',
  play: '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
  download: '<path d="M12 3v12M7 11l5 5 5-5M5 21h14"/>',
  upload: '<path d="M12 17V5M7 9l5-5 5 5M5 21h14"/>',
  sparkles: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4.5 4.5"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5h10"/>',
  image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m3 17 5-4 4 3 3-2 6 5"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5M3 17l9 5 9-5"/>',
  palette: '<path d="M12 3a9 9 0 1 0 0 18h1a2 2 0 0 0 0-4h-1a2 2 0 0 1 0-4h4a5 5 0 0 0 0-10z"/><circle cx="8" cy="9" r="1" fill="currentColor"/><circle cx="12" cy="7" r="1" fill="currentColor"/><circle cx="16" cy="9" r="1" fill="currentColor"/>',
  scissors: '<circle cx="6" cy="7" r="2"/><circle cx="6" cy="17" r="2"/><path d="M8 8.5 20 18M8 15.5 20 6"/>',
  expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  collage: '<rect x="3" y="3" width="8" height="8" rx="1"/><rect x="13" y="3" width="8" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 7.5-8 9-4.5-1.5-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
  chart: '<path d="M4 20V4M4 20h16"/><path d="m7 15 3-4 3 2 5-6"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  wand: '<path d="m4 20 11-11M14 5l1-3M19 10l3-1M18 4l2-2"/>',
  refresh: '<path d="M20 11a8 8 0 1 0-2 6M20 5v6h-6"/>',
  chevron: '<path d="m9 6 6 6-6 6"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>',
  lock: '<rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  bolt: '<path d="M13 2 4 14h6l-1 8 9-12h-6z"/>',
  code: '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M14 4l-4 16"/>',
};

export const ICON_KEYS = Object.keys(ICONS);

export function icon(name, size = 18) {
  const inner = ICONS[name] || ICONS.sparkles;
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;
}

export const CAT_ICONS = { culture: "wall", print: "print", brand: "brand", exhibition: "booth", signage: "sign", event_material: "event", packaging: "pack", ecommerce: "shop" };
export const TOOL_ICONS = { edit: "wand", quality: "sparkles", modify: "scissors", format: "layers", size: "expand", analyze: "search", product: "image", batch: "collage" };

export const esc = (value = "") => String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));

export const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export function toast(message) {
  const node = document.querySelector("#toast");
  if (!node) return;
  node.textContent = message;
  node.classList.add("show");
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => node.classList.remove("show"), 2800);
}

async function request(url, options = {}) {
  let response;
  const headers = { "X-Client-Id": clientId, ...(options.headers || {}) };
  try {
    response = await fetch(url, { ...options, headers });
  } catch (error) {
    throw new Error("无法连接本地服务，请确认后端已启动");
  }
  const type = response.headers.get("content-type") || "";
  let data = {};
  if (type.includes("application/json")) {
    try { data = await response.json(); } catch { data = {}; }
  }
  if (!response.ok) {
    const detail = data.detail ?? data.error ?? "";
    const message = typeof detail === "string" ? detail : (detail && detail.message) || "请求失败，请稍后重试";
    const error = new Error(message);
    error.status = response.status;
    error.data = data;
    if (response.status === 402) showUpgrade(typeof detail === "object" ? detail : {});
    throw error;
  }
  if ((options.method || "GET").toUpperCase() === "POST" && url.startsWith("/api/") && !url.startsWith("/api/billing")) {
    refreshBilling();
  }
  return data;
}

export const api = {
  get: (url) => request(url),
  post: (url, body) => request(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
  form: (url, form) => request(url, { method: "POST", body: form }),
};

export const fileURL = (path) => (!path ? "" : path.startsWith("blob:") ? path : `${path}${path.includes("?") ? "&" : "?"}v=${Date.now()}`);

export function showImage(src) {
  const box = document.querySelector("#lightbox");
  if (!box) return;
  box.querySelector("img").src = src;
  box.hidden = false;
}

export function closeLightbox() {
  const box = document.querySelector("#lightbox");
  if (box) box.hidden = true;
}

export function download(url, name = "岚坊作品.png") {
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.target = "_blank";
  document.body.appendChild(link);
  link.click();
  link.remove();
}

export function setBusy(button, busy, label = "处理中…") {
  if (!button) return;
  button.disabled = busy;
  if (busy) {
    button.dataset.original = button.innerHTML;
    button.innerHTML = `<span class="spinner"></span><span>${esc(label)}</span>`;
  } else if (button.dataset.original) {
    button.innerHTML = button.dataset.original;
    delete button.dataset.original;
  }
}

export function openModal(html, onMount) {
  const root = document.querySelector("#modal-root");
  root.innerHTML = `<div class="modal-mask"><div class="modal" role="dialog" aria-modal="true">${html}</div></div>`;
  const mask = root.querySelector(".modal-mask");
  const close = () => { root.innerHTML = ""; };
  mask.addEventListener("click", (event) => { if (event.target === mask) close(); });
  root.querySelectorAll("[data-close]").forEach((node) => node.addEventListener("click", close));
  document.addEventListener("keydown", function onKey(event) {
    if (event.key === "Escape") { close(); document.removeEventListener("keydown", onKey); }
  });
  if (onMount) onMount(root.querySelector(".modal"), close);
  const first = root.querySelector("input,textarea,button");
  if (first) setTimeout(() => first.focus(), 40);
  return close;
}

export function uploadZone(id, label = "上传一张图片", note = "PNG / JPG / WEBP · 最大 15MB", multiple = false) {
  return `<label class="upload-zone" for="${id}"><input id="${id}" type="file" accept="image/png,image/jpeg,image/webp,image/*" ${multiple ? "multiple" : ""}/><span><span class="upload-icon">${icon("upload", 19)}</span><strong>${esc(label)}</strong><small>${esc(note)}</small></span></label>`;
}

export function bindUpload(id, previewId) {
  const input = document.querySelector("#" + id);
  const preview = previewId ? document.querySelector("#" + previewId) : null;
  if (!input) return;
  const zone = input.closest(".upload-zone");
  const paint = (file) => {
    if (!preview || !file) return;
    preview.innerHTML = `<img src="${URL.createObjectURL(file)}" alt="上传预览"/>`;
  };
  input.addEventListener("change", () => paint(input.files[0]));
  if (zone) {
    zone.addEventListener("dragover", (event) => { event.preventDefault(); zone.classList.add("dragging"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("dragging"));
    zone.addEventListener("drop", (event) => {
      event.preventDefault();
      zone.classList.remove("dragging");
      const file = event.dataTransfer.files[0];
      if (!file) return;
      const transfer = new DataTransfer();
      transfer.items.add(file);
      input.files = transfer.files;
      input.dispatchEvent(new Event("change"));
    });
  }
}

export function currentFiles(id) {
  const input = document.querySelector("#" + id);
  return input && input.files ? [...input.files] : [];
}

export const fmtDate = (value) => {
  if (!value) return "";
  try { return new Date(value).toLocaleString("zh-CN", { month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }); }
  catch { return value; }
};

export const pageNames = {
  home: "首页", studio: "设计工作台", freegen: "自由创作生图", vector: "图片转矢量", tools: "AI 实用工具",
  upscale: "图片转高清", space: "平面转空间", store: "店铺一键装修", model3d: "效果图转 3D", video: "视频生成",
  geo: "AI 智能获客", agent: "AI 技能助手", cases: "案例库", workspace: "工作台", guide: "操作教程", catalog: "场景全案",
  wall: "文化墙材质效果·报价", gen: "文生图", pricing: "定价与套餐",
};

export function featureById(id) {
  return (state.meta?.features || []).find((item) => item.id === id) || null;
}
export function categoryById(id) {
  return (state.meta?.categories || []).find((item) => item.id === id) || null;
}
export function toolById(id) {
  return (state.meta?.tools || []).find((item) => item.id === id) || null;
}
export function videoById(id) {
  return (state.meta?.videos || []).find((item) => item.id === id) || null;
}
export function ratioOptions(selected = "smart") {
  return (state.meta?.ratios || []).map((item) => `<option value="${item.id}" ${item.id === selected ? "selected" : ""}>${esc(item.name)}</option>`).join("");
}

export function navTo(path) {
  if (location.hash === path) {
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  } else {
    location.hash = path;
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

export function breadcrumb(items) {
  return `<div class="breadcrumb">${items.map((item, index) => (index ? `<span class="sep">/</span>` : "") + (item.href ? `<a href="${item.href}">${esc(item.label)}</a>` : `<span>${esc(item.label)}</span>`)).join("")}</div>`;
}

export function pageTitle(title, desc, actions = "") {
  return `<div class="page-title-row"><div><h1>${title}</h1><p>${desc}</p></div>${actions ? `<div class="title-actions">${actions}</div>` : ""}</div>`;
}

export async function loadHistory() {
  try {
    const data = await api.get("/api/history?limit=36");
    state.history = data.items || [];
  } catch { /* 离线时保留旧数据 */ }
  return state.history;
}

export function historyKind(kind) {
  return ({
    design: "设计提案", space: "空间预览", tool: "图片处理", vector: "矢量文件", copy: "营销文案",
    lead_plan: "获客计划", geo_plan: "AI 获客", agent: "助手对话", freegen: "自由生图",
    store: "店铺装修", model3d: "3D 模型", upscale: "高清放大", video: "视频分镜",
  })[kind] || kind;
}

export function applyBilling(data) {
  billing.account = data.account || billing.account;
  billing.plans = data.plans || billing.plans;
  billing.packs = data.packs || billing.packs;
  billing.costs = data.costs || billing.costs;
  billing.loaded = true;
  paintCredit();
  return billing;
}

export async function refreshBilling() {
  try {
    applyBilling(await request("/api/billing"));
  } catch (error) {
    /* 离线或后端未启动时静默，不打断主流程 */
  }
  return billing;
}

function paintCredit() {
  const chip = document.querySelector("#credit-chip");
  const account = billing.account;
  if (!chip) return;
  if (!account) { chip.hidden = true; return; }
  chip.hidden = false;
  chip.innerHTML = `<span class="cc-dot"></span><b>${account.credits}</b> 积分`;
  chip.title = `${account.plan_name} · 剩余 ${account.credits} 积分 · 点击查看套餐`;
  chip.classList.toggle("low", account.credits < 40);
}

export function showUpgrade(detail = {}) {
  if (document.querySelector("#modal-root .modal-mask")) return;
  const plans = billing.plans.filter((plan) => !plan.custom && plan.price > 0).slice(0, 2);
  const balance = detail.balance ?? billing.account?.credits ?? 0;
  openModal(`
    <button class="modal-close" data-close aria-label="关闭">×</button>
    <div class="upgrade-head">
      <span class="upgrade-badge">${icon("bolt", 13)} 积分不足</span>
      <h2>把额度补齐，继续出稿</h2>
      <p>本次需要 <b>${esc(detail.cost ?? "-")}</b> 积分，当前余额 <b>${esc(balance)}</b>。升级套餐或购买加油包后即可继续，演示环境不会真实扣款。</p>
    </div>
    <div class="upgrade-plans">${plans.map((plan) => `<a class="upgrade-plan" href="#/pricing"><strong>${esc(plan.name)}</strong><span>¥${plan.price}/月</span><small>每月 ${plan.credits} 积分</small></a>`).join("")}</div>
    <div class="modal-actions"><button class="btn ghost" data-close>稍后再说</button><a class="btn primary" href="#/pricing">查看全部套餐 ${icon("arrow", 14)}</a></div>
  `, (modal, close) => {
    modal.querySelectorAll('a[href="#/pricing"]').forEach((link) => link.addEventListener("click", close));
  });
}

export function initChrome() {
  const nav = document.querySelector("#main-nav");
  const toggle = document.querySelector("#menu-toggle");
  if (toggle) toggle.addEventListener("click", () => nav.classList.toggle("open"));
  nav?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => nav.classList.remove("open")));
  document.querySelectorAll(".nav-item > button").forEach((button) => {
    button.addEventListener("click", () => {
      if (window.innerWidth <= 980) {
        const parent = button.parentElement;
        parent.classList.toggle("open");
      }
    });
  });
  // 导航下拉内容
  const catalogMenu = document.querySelector("#catalog-menu");
  if (catalogMenu && state.meta) {
    catalogMenu.innerHTML = state.meta.categories.map((cat) => `<a href="#/catalog?cat=${cat.id}"><b>${esc(cat.name)}</b><small>${esc(cat.desc)}</small></a>`).join("") + `<a href="#/catalog"><b>全部场景</b><small>37 类广告设计一次看完</small></a><a href="#/studio/culture_wall"><b>文化墙材质报价</b><small>效果图 + 材质区间</small></a>`;
  }
  const videoMenu = document.querySelector("#video-menu");
  if (videoMenu && state.meta) {
    videoMenu.innerHTML = state.meta.videos.map((item) => `<a href="#/video/${item.id}"><b>${esc(item.name)}</b><small>${esc(item.desc)}</small></a>`).join("");
  }
  // 客服悬浮卡
  document.querySelectorAll(".dock-min").forEach((button) => button.addEventListener("click", () => {
    const card = button.closest(".dock-card");
    card.classList.toggle("collapsed");
    button.textContent = card.classList.contains("collapsed") ? "+" : "−";
  }));
  const reopen = document.querySelector("#dock-reopen");
  if (reopen) reopen.addEventListener("click", () => {
    document.querySelectorAll(".dock-card").forEach((card) => card.classList.remove("collapsed"));
    reopen.hidden = true;
  });
  document.querySelector("#copy-wechat")?.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText("lanfang-ai"); toast("客服微信 lanfang-ai 已复制"); }
    catch { toast("客服微信：lanfang-ai"); }
  });
  document.querySelector("#login-btn")?.addEventListener("click", showLogin);
  document.querySelector("#credit-chip")?.addEventListener("click", () => navTo("#/pricing"));
  document.querySelector("#header-search")?.addEventListener("click", showSearch);
  refreshBilling();
  document.querySelector("#lightbox")?.addEventListener("click", (event) => {
    if (event.target.id === "lightbox" || event.target.classList.contains("lightbox-close")) closeLightbox();
  });
  document.querySelector(".footer-inner")?.insertAdjacentHTML("beforeend", "");
}

export function showLogin() {
  openModal(`
    <button class="modal-close" data-close aria-label="关闭">×</button>
    <h2>进入岚坊 AI+ 工作台</h2>
    <p>这是一个可直接运行的本地演示工作台，不需要注册。所有生成结果保存在项目本地的 outputs 目录，密钥只从服务端环境变量读取。</p>
    <ul class="modal-list">
      <li><b>01</b><span>37 类广告设计场景，一次生成 1-4 个方向</span></li>
      <li><b>02</b><span>26 种图片工具、SVG 分层、高清放大与 3D 高度场</span></li>
      <li><b>03</b><span>AI 工具调用助手、GEO 获客内容包与视频分镜</span></li>
    </ul>
    <div class="alert blue">${icon("info", 15)}<span>未配置模型密钥时，设计排版、图片处理和分镜均可在本机完成。</span></div>
    <div class="modal-actions"><button class="btn ghost" data-close>稍后再说</button><a class="btn primary" href="#/workspace" data-close>进入工作台</a></div>
  `, (modal, close) => {
    modal.querySelector('a[href="#/workspace"]').addEventListener("click", close);
  });
}

export function showSearch() {
  openModal(`
    <button class="modal-close" data-close aria-label="关闭">×</button>
    <h2>搜索功能</h2>
    <p>输入场景、工具或页面名称，例如「文化墙」「抠图」「数字人」。</p>
    <div class="search-modal"><input id="global-search" placeholder="搜索 37 类设计场景与 26 个图片工具…" autocomplete="off"/></div>
    <div class="search-results" id="search-results"></div>
  `, (modal, close) => {
    const input = modal.querySelector("#global-search");
    const results = modal.querySelector("#search-results");
    const pool = [];
    (state.meta?.features || []).forEach((item) => pool.push({ type: "设计场景", name: item.name, desc: item.desc, href: `#/studio/${item.id}`, icon: CAT_ICONS[item.cat] || "sparkles" }));
    (state.meta?.tools || []).forEach((item) => pool.push({ type: "图片工具", name: item.name, desc: item.hint, href: `#/tools?tool=${item.id}`, icon: "tools" }));
    (state.meta?.videos || []).forEach((item) => pool.push({ type: "视频", name: item.name, desc: item.desc, href: `#/video/${item.id}`, icon: "video" }));
    pool.push(
      { type: "页面", name: "自由创作生图", desc: "文本描述生成视觉稿", href: "#/freegen", icon: "sparkles" },
      { type: "页面", name: "图片转矢量", desc: "SVG 色块与分层", href: "#/vector", icon: "vector" },
      { type: "页面", name: "图片转高清", desc: "2× / 4× 放大", href: "#/upscale", icon: "upscale" },
      { type: "页面", name: "店铺一键装修", desc: "户型图生成效果图", href: "#/store", icon: "store" },
      { type: "页面", name: "效果图转 3D", desc: "高度场与 OBJ 导出", href: "#/model3d", icon: "cube" },
      { type: "页面", name: "AI 智能获客", desc: "GEO 内容包", href: "#/geo", icon: "geo" },
      { type: "页面", name: "AI 技能助手", desc: "多轮工具调用", href: "#/agent", icon: "chat" },
      { type: "页面", name: "定价与套餐", desc: "订阅、积分包与演示支付", href: "#/pricing", icon: "bolt" },
    );
    const paint = (keyword) => {
      const key = (keyword || "").trim().toLowerCase();
      const rows = (key ? pool.filter((item) => (item.name + item.desc + item.type).toLowerCase().includes(key)) : pool).slice(0, 12);
      results.innerHTML = rows.length ? rows.map((item) => `<a class="search-item" href="${item.href}"><span class="si-ico">${icon(item.icon, 16)}</span><span><strong>${esc(item.name)}</strong><small>${esc(item.type)} · ${esc(item.desc)}</small></span></a>`).join("") : `<div class="empty">没有找到，换个关键词试试</div>`;
      results.querySelectorAll("a").forEach((link) => link.addEventListener("click", close));
    };
    input.addEventListener("input", () => paint(input.value));
    paint("");
  });
}
