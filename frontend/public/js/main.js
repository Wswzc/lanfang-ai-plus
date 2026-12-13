// 启动、路由与全局状态。
import { api, billing, state, initChrome, pageNames, refreshBilling } from "./core.js";
import { renderHome, renderCatalog } from "./pages/home.js";
import { renderStudio } from "./pages/studio.js";
import { renderFreegen } from "./pages/freegen.js";
import { renderVector } from "./pages/vector.js";
import { renderTools } from "./pages/tools.js";
import { renderUpscale } from "./pages/upscale.js";
import { renderSpace, renderStore, renderModel3D } from "./pages/space.js";
import { renderVideo, renderAgent } from "./pages/media.js";
import { renderGrowth } from "./pages/growth.js";
import { renderCases, renderWorkspace, renderGuide } from "./pages/misc.js";
import { renderPricing } from "./pages/pricing.js";
import { renderNotFound } from "./pages/misc.js";

const ROUTES = [
  [/^\/$/, () => renderHome()],
  [/^\/catalog$/, () => renderCatalog()],
  [/^\/studio\/([\w-]+)$/, (match) => renderStudio(match[1])],
  [/^\/freegen$/, () => renderFreegen()],
  [/^\/vector$/, () => renderVector()],
  [/^\/tools$/, () => renderTools()],
  [/^\/upscale$/, () => renderUpscale()],
  [/^\/space$/, () => renderSpace()],
  [/^\/store$/, () => renderStore()],
  [/^\/model3d$/, () => renderModel3D()],
  [/^\/video(?:\/([\w-]+))?$/, (match) => renderVideo(match[1] || "digital_human")],
  [/^\/geo$/, () => renderGrowth()],
  [/^\/agent$/, () => renderAgent()],
  [/^\/cases$/, () => renderCases()],
  [/^\/workspace$/, () => renderWorkspace()],
  [/^\/guide$/, () => renderGuide()],
  [/^\/pricing$/, () => renderPricing()],
];

function navKey(path) {
  if (path === "/") return "home";
  if (path === "/studio/culture_wall") return "wall";
  if (["/freegen", "/vector", "/model3d"].includes(path)) return "gen";
  if (path.startsWith("/studio/") || path === "/catalog") return "catalog";
  if (path.startsWith("/video")) return "video";
  if (path === "/tools") return "tools";
  if (path === "/geo") return "geo";
  if (path === "/cases") return "cases";
  if (path === "/workspace") return "workspace";
  if (path === "/guide") return "guide";
  if (path === "/pricing") return "pricing";
  return "";
}

async function route() {
  const raw = (location.hash || "#/").replace(/^#/, "");
  const path = (raw.split("?")[0] || "/").replace(/\/+$/, "") || "/";
  const key = navKey(path);
  document.querySelectorAll("#main-nav [data-nav]").forEach((node) => node.classList.toggle("active", node.dataset.nav === key));
  document.querySelectorAll("#main-nav a").forEach((node) => {
    if (node.closest(".nav-item")) return;
    const href = node.getAttribute("href") || "";
    node.classList.toggle("active", href === "#" + path);
  });
  const found = ROUTES.find(([regex]) => regex.test(path));
  if (!found) { renderNotFound(); return; }
  if (path === "/pricing" && !billing.loaded) await refreshBilling();
  try {
    await found[1](path.match(found[0]));
    const feature = path.startsWith("/studio/") ? (state.meta?.features || []).find((item) => item.id === path.split("/")[2]) : null;
    document.title = `${feature ? feature.name : (pageNames[key] || "岚坊 AI+")} - 岚坊 AI+`;
  } catch (error) {
    console.error(error);
    renderNotFound();
  }
  if (location.hash !== "#/") window.scrollTo(0, 0);
}

async function boot() {
  const view = document.querySelector("#view");
  view.innerHTML = `<div class="container" style="padding:60px 0"><div class="skeleton" style="height:54px;border-radius:16px;margin-bottom:18px"></div><div class="skeleton" style="height:120px;border-radius:18px;margin-bottom:18px"></div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px"><div class="skeleton" style="height:210px;border-radius:16px"></div><div class="skeleton" style="height:210px;border-radius:16px"></div><div class="skeleton" style="height:210px;border-radius:16px"></div></div></div>`;
  try {
    const [meta, cases, health, history] = await Promise.all([
      api.get("/api/meta"),
      api.get("/api/cases").catch(() => ({ items: [] })),
      api.get("/api/health").catch(() => null),
      api.get("/api/history?limit=36").catch(() => ({ items: [] })),
    ]);
    state.meta = meta;
    state.cases = cases.items || [];
    state.health = health;
    state.history = history.items || [];
    state.providerReady = !!(health?.providers?.image || health?.providers?.chat);
    initChrome();
    window.addEventListener("hashchange", route);
    await route();
  } catch (error) {
    view.innerHTML = `<div class="container" style="padding:80px 0"><div class="empty panel" style="padding:70px 20px"><div class="empty-ico">!</div><div><b>无法加载本地服务</b><br/>${error.message}<br/>请确认 <code>Y:\\image\\scripts\\start.ps1</code> 正在运行，然后刷新页面。</div></div></div>`;
  }
}

boot();
