// 首页与场景目录。
import { api, esc, icon, state, navTo, toast, historyKind, CAT_ICONS, TOOL_ICONS, showImage, fileURL, openModal } from "../core.js";

let activeCategory = "culture";
let heroSkill = "";
let heroRatio = "smart";

function featuredCard(item) {
  return `<a class="feature-card tone-${item.tone} ${item.size === "small" ? "small" : ""}" href="${item.route}">
    ${item.badge ? `<span class="fc-badge">${esc(item.badge)}</span>` : ""}
    <div class="fc-text"><h3>${esc(item.title)}</h3><p>${esc(item.desc)}</p></div>
    <span class="fc-cta">立即使用 ${icon("arrow", 13)}</span>
    <span class="fc-art"><img src="/api/showcase/${item.id}.png?width=${item.size === "small" ? 420 : 620}" alt="${esc(item.title)}" ${item.size === "small" ? 'loading="lazy"' : ""}/></span>
  </a>`;
}

function catalogCard(feature) {
  return `<a class="catalog-card" href="#/studio/${feature.id}">
    <span class="cc-art"><img src="/api/showcase/${feature.id}.png?width=240" alt="${esc(feature.name)}" loading="lazy"/></span>
    <span class="cc-body"><strong>${esc(feature.name)}</strong><small>${esc(feature.desc)}</small></span>
  </a>`;
}

export function catalogSection(categoryId = activeCategory) {
  const meta = state.meta;
  const category = meta.categories.find((item) => item.id === categoryId) || meta.categories[0];
  const features = meta.features.filter((item) => item.cat === category.id);
  return `<section class="section-block" id="catalog-section">
    <div class="section-head"><div><div class="section-kicker">SCENE LIBRARY</div><h2>场景全案</h2><p>${esc(category.desc)}</p></div><a class="link-more" href="#/catalog">全部 37 类 ${icon("arrow", 14)}</a></div>
    <div class="catalog-layout">
      <div class="cat-tabs">${meta.categories.map((cat) => `<button class="cat-tab ${cat.id === category.id ? "active" : ""}" data-cat="${cat.id}"><span class="cat-ico">${icon(CAT_ICONS[cat.id] || "grid", 17)}</span>${esc(cat.name)}</button>`).join("")}</div>
      <div>
        <div class="cat-panel-head"><h3>${esc(category.name)}</h3><p>${esc(category.desc)}</p></div>
        <div class="catalog-grid">${features.map(catalogCard).join("")}${category.id === "culture" ? `
          <a class="catalog-card" href="#/studio/culture_wall"><span class="cc-art"><img src="/api/showcase/relief_wall.png?width=240" alt="材质报价" loading="lazy"/></span><span class="cc-body"><strong>材质效果 · 报价</strong><small>按面积与工艺估算参考区间</small></span></a>
          <a class="catalog-card" href="#/space"><span class="cc-art"><img src="/api/showcase/store.png?width=240" alt="平面转空间" loading="lazy"/></span><span class="cc-body"><strong>平面转空间</strong><small>把设计稿叠进空间看比例</small></span></a>
          <a class="catalog-card" href="#/model3d"><span class="cc-art"><img src="/api/showcase/model3d.png?width=240" alt="效果图转 3D" loading="lazy"/></span><span class="cc-body"><strong>效果图转 3D</strong><small>导出 OBJ 高度场模型</small></span></a>
          <a class="catalog-card" href="#/cases"><span class="cc-art"><img src="/api/showcase/banner.png?width=240" alt="看案例" loading="lazy"/></span><span class="cc-body"><strong>看更多案例</strong><small>12 个虚构提案覆盖常见场景</small></span></a>` : ""}</div>
      </div>
    </div>
  </section>`;
}

function videoSection() {
  return `<section class="section-block">
    <div class="section-head"><div><div class="section-kicker">AI VIDEO</div><h2>视频生成</h2><p>数字人、爆款复刻、首尾帧动画与直播切片，先生成分镜和动态预览。</p></div><a class="link-more" href="#/video/digital_human">进入视频工作台 ${icon("arrow", 14)}</a></div>
    <div class="video-grid">${state.meta.videos.map((item) => `<a class="video-card" href="#/video/${item.id}">
      <img src="/api/showcase/${item.id}.png?width=720" alt="${esc(item.name)}" loading="lazy"/>
      <span class="vc-grad"></span><span class="vc-play">${icon("play", 13)}</span>
      <span class="vc-body"><h4>${esc(item.name)}</h4><p>${esc(item.desc)}</p><span class="vc-btn">生成视频 →</span></span>
    </a>`).join("")}</div>
  </section>`;
}

function toolsSection() {
  const recent = state.history.find((item) => item.image && String(item.image).startsWith("/outputs/"));
  const meta = state.meta;
  return `<section class="section-block">
    <div class="section-head"><div><div class="section-kicker">AI IMAGE TOOLS</div><h2>AI 处理图片工具</h2><p>26 种处理能力，从抠图、换背景到高清放大、智能扩图和多尺寸导出。</p></div><a class="link-more" href="#/tools">打开工具箱 ${icon("arrow", 14)}</a></div>
    <div class="tools-layout">
      <div class="tool-group-grid">${meta.tool_groups.map((group) => `<button class="tool-group" data-group="${group.id}">
        <span class="tg-ico" style="background:${group.accent}">${icon(TOOL_ICONS[group.id] || "tools", 19)}</span>
        <strong>${esc(group.name)}</strong><small>${esc(group.desc)}</small>
      </button>`).join("")}</div>
      <aside class="recent-card">
        <h3>最近使用 <a href="#/workspace">全部作品 →</a></h3>
        ${recent ? `<div class="recent-thumb" data-lightbox="${esc(recent.image)}"><img src="${fileURL(recent.image)}" alt="最近作品"/></div><div class="recent-meta"><strong>${esc(recent.brand || recent.tool || historyKind(recent.kind))}</strong><small>${historyKind(recent.kind)}</small></div><div class="recent-actions"><button class="mini-btn" data-lightbox="${esc(recent.image)}">预览</button><a class="mini-btn primary" href="#/workspace">工作台</a></div>`
          : `<div class="recent-thumb"><img src="/api/showcase/menu.png?width=420" alt="菜单示例" loading="lazy"/></div><div class="recent-meta"><strong>菜单</strong><small>示例</small></div><div class="recent-actions"><a class="mini-btn" href="#/studio/menu">做同款</a><a class="mini-btn primary" href="#/tools">工具箱</a></div>`}
      </aside>
    </div>
  </section>`;
}

function trustStrip() {
  return `<section class="trust-strip">
    <div class="trust-stat"><b>37</b><span>类广告设计场景</span></div>
    <div class="trust-stat"><b>26</b><span>个图片处理工具</span></div>
    <div class="trust-stat"><b>4</b><span>类视频分镜模板</span></div>
    <div class="trust-stat"><b>12</b><span>个可复用提案案例</span></div>
    <div class="trust-note">${icon("shield", 14)} 本地渲染不消耗模型成本 · 密钥只留在服务端</div>
  </section>`;
}

function pricingTeaser() {
  return `<section class="pricing-teaser">
    <div class="pt-copy">
      <div class="section-kicker">PRICING</div>
      <h2>先免费跑通一版，再按出稿量升级</h2>
      <p>体验版送 500 积分；专业版 ¥99/月含 1500 积分，够一家门店客户来回改十版。积分同时用于真实生图、视频分镜与 3D 导出。</p>
      <div class="pt-actions"><a class="btn primary" href="#/pricing">查看定价与积分 ${icon("arrow", 15)}</a><a class="btn ghost" href="#/studio/culture_wall">免费做一版</a></div>
    </div>
    <div class="pt-plans">
      <div class="pt-plan"><small>体验版</small><b>¥0</b><span>500 积分 / 永久</span></div>
      <div class="pt-plan hot"><small>专业版</small><b>¥99<em>/月</em></b><span>1500 积分 / 月</span></div>
      <div class="pt-plan"><small>工作室版</small><b>¥299<em>/月</em></b><span>6000 积分 / 3 席位</span></div>
    </div>
  </section>`;
}

function guideStrip() {  return `<section class="guide-strip">
    <div><div class="section-kicker" style="color:#7ee7ff">GET STARTED</div><h2>四步做出一版能沟通的方案</h2><p>从场景、brief 到方向和下载，全部在本地完成；需要更强视觉时再接入模型。</p><a class="gs-btn" href="#/guide">查看操作教程 ${icon("arrow", 14)}</a></div>
    <div class="guide-steps">${state.meta.guide.map((step) => `<div class="guide-step"><b>${esc(step.step)}</b><strong>${esc(step.title)}</strong><span>${esc(step.body)}</span></div>`).join("")}</div>
  </section>`;
}

export function renderHome() {
  activeCategory = "culture";
  const featured = state.meta.featured;
  const view = document.querySelector("#view");
  view.innerHTML = `
  <section class="home-hero">
    <div class="hero-inner">
      <div class="hero-kicker"><i></i>自研设计知识库 · 37 类场景 · 本地可运行</div>
      <h1>自研知识库，出图稳定可落地<br/><em>广告行业 AI 智能体工作台</em></h1>
      <p class="hero-sub">从门头、文化墙到海报包装，把 brief 变成可继续修改的设计方向。 <b>图片、文案、分镜与获客内容一处完成。</b></p>
      <div class="prompt-card" id="hero-card">
        <div class="prompt-main">
          <button class="prompt-attach" id="hero-attach" type="button" title="添加参考图片">${icon("plus", 20)}</button>
          <textarea id="hero-prompt" placeholder="请描述你想生成或修改的图片内容，可粘贴或拖入图片（≤20 MB）。例如：为新开的茶饮店做一张傍晚暖光的门头效果图，品牌名「山岚茶铺」。"></textarea>
        </div>
        <div class="prompt-tray" id="hero-tray"></div>
        <div class="prompt-toolbar">
          <button class="tool-pill" id="hero-skill" type="button">${icon("sparkles", 15)} <span>${heroSkill ? esc(heroSkill) : "技能"}</span></button>
          <button class="tool-pill" id="hero-logo" type="button">${icon("plus", 14)} Logo</button>
          <button class="tool-pill" id="hero-scene" type="button">${icon("plus", 14)} 现场图</button>
          <button class="tool-pill" type="button" id="hero-fixed">${icon("print", 14)} 固定文案</button>
          <span class="tool-pill free">${icon("bolt", 14)} 新用户 500 积分</span>
          <label class="tool-pill ratio">比例
            <select id="hero-ratio" style="border:0;background:transparent;font-size:12px;outline:0;color:#4b5a71;cursor:pointer">
              <option value="smart">智能</option><option value="1:1">1:1</option><option value="4:3">4:3</option><option value="3:4">3:4</option><option value="16:9">16:9</option><option value="9:16">9:16</option>
            </select>
          </label>
          <button class="prompt-send" id="hero-send" type="button" aria-label="开始创作">${icon("arrow", 20)}</button>
        </div>
        <p class="hero-hint">文字描述越具体，排版越接近可落地方案。生成内容为草案，制作前请复核。</p>
      </div>
      <div class="hot-tags"><span>热门功能：</span><a href="#/studio/culture_wall">文化墙</a><a href="#/vector">图片转矢量</a><a href="#/studio/storefront">门头招牌</a><a href="#/studio/landscape">景观小品</a><a href="#/studio/signage">标识标牌</a></div>
    </div>
    <div class="featured-wrap container">
      <div class="feature-row large">${featured.slice(0, 3).map(featuredCard).join("")}</div>
      <div class="feature-row small">${featured.slice(3).map(featuredCard).join("")}</div>
    </div>
  </section>
  <div class="container home-sections">
    ${trustStrip()}
    ${catalogSection()}
    ${videoSection()}
    ${toolsSection()}
    ${pricingTeaser()}
    ${guideStrip()}
  </div>`;
  bindHome();
}

function bindHome() {
  const input = document.querySelector("#hero-prompt");
  const tray = document.querySelector("#hero-tray");
  const renderTray = () => {
    tray.innerHTML = (state.pendingRefs || []).map((item, index) => `<span class="tray-file"><img src="${item.data}" alt="参考图"/><span>${esc(item.name).slice(0, 14)}</span><button data-remove="${index}" aria-label="移除">×</button></span>`).join("");
    tray.querySelectorAll("[data-remove]").forEach((button) => button.addEventListener("click", () => {
      state.pendingRefs.splice(Number(button.dataset.remove), 1);
      renderTray();
    }));
  };
  state.pendingRefs = state.pendingRefs || [];
  renderTray();
  const pick = (title) => {
    const file = document.createElement("input");
    file.type = "file";
    file.accept = "image/*";
    file.multiple = true;
    file.addEventListener("change", () => {
      [...file.files].slice(0, 4).forEach((item) => {
        const reader = new FileReader();
        reader.onload = () => {
          state.pendingRefs.push({ name: item.name, data: reader.result });
          renderTray();
        };
        reader.readAsDataURL(item);
      });
      if (file.files.length) toast(`已添加${title}参考图`);
    });
    file.click();
  };
  document.querySelector("#hero-attach").addEventListener("click", () => pick("图片"));
  document.querySelector("#hero-logo").addEventListener("click", () => pick("Logo"));
  document.querySelector("#hero-scene").addEventListener("click", () => pick("现场图"));
  document.querySelector("#hero-skill").addEventListener("click", chooseSkill);
  document.querySelector("#hero-fixed").addEventListener("click", () => {
    input.value = "为新店做一版门头与开业海报，品牌名「山岚茶铺」，傍晚暖光，木格栅和暖白发光字，文案固定为「一盏山茶，等你来坐」。";
    toast("已填入一段固定文案示例");
  });
  document.querySelector("#hero-ratio").addEventListener("change", (event) => { heroRatio = event.target.value; });
  document.querySelector("#hero-ratio").value = heroRatio;
  const send = () => {
    const prompt = input.value.trim();
    if (!prompt) { input.focus(); toast("先写一句你想做什么"); return; }
    state.pendingPrompt = prompt;
    if (heroSkill) {
      const feature = state.meta.features.find((item) => item.name === heroSkill);
      if (feature) { navTo(`#/studio/${feature.id}`); return; }
    }
    navTo(`#/freegen?prompt=${encodeURIComponent(prompt.slice(0, 300))}&ratio=${heroRatio}`);
  };
  document.querySelector("#hero-send").addEventListener("click", send);
  input.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") send();
  });
  document.querySelectorAll("[data-group]").forEach((button) => button.addEventListener("click", () => navTo(`#/tools?group=${button.dataset.group}`)));
  document.querySelectorAll("[data-lightbox]").forEach((node) => node.addEventListener("click", () => showImage(node.dataset.lightbox)));
  bindCatalogTabs();
}

function bindCatalogTabs() {
  document.querySelectorAll("[data-cat]").forEach((button) => button.addEventListener("click", () => {
    activeCategory = button.dataset.cat;
    const section = document.querySelector("#catalog-section");
    const wrapper = document.createElement("div");
    wrapper.innerHTML = catalogSection(activeCategory);
    section.replaceWith(wrapper.firstElementChild);
    bindCatalogTabs();
  }));
}

function chooseSkill() {
  const categories = state.meta.categories;
  openModal(`
      <button class="modal-close" data-close aria-label="关闭">×</button>
      <h2>选择一个技能</h2>
      <p>选定场景后，会带着你的描述进入对应的工作台。</p>
      <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:14px">
        ${categories.map((cat) => `<button class="btn ghost" data-skill-cat="${cat.id}" style="justify-content:flex-start">${icon(CAT_ICONS[cat.id] || "grid", 16)} ${esc(cat.name)}</button>`).join("")}
      </div>
      <div id="skill-features" style="display:flex;flex-wrap:wrap;gap:7px;margin-top:14px"></div>
    `, (modal, close) => {
      const box = modal.querySelector("#skill-features");
      const paint = (catId) => {
        const features = state.meta.features.filter((item) => item.cat === catId);
        box.innerHTML = features.map((item) => `<button class="tool-chip" data-skill="${esc(item.name)}">${esc(item.name)}</button>`).join("");
        box.querySelectorAll("[data-skill]").forEach((button) => button.addEventListener("click", () => {
          heroSkill = button.dataset.skill;
          const label = document.querySelector("#hero-skill span");
          if (label) label.textContent = heroSkill;
          const feature = state.meta.features.find((item) => item.name === heroSkill);
          if (feature) {
            state.pendingPrompt = document.querySelector("#hero-prompt").value.trim();
            close();
            navTo(`#/studio/${feature.id}`);
          }
        }));
      };
      paint(categories[0].id);
      modal.querySelectorAll("[data-skill-cat]").forEach((button) => button.addEventListener("click", () => paint(button.dataset.skillCat)));
    });
}

export function renderCatalog() {
  const params = new URLSearchParams((location.hash.split("?")[1] || ""));
  activeCategory = params.get("cat") || activeCategory;
  const category = state.meta.categories.find((item) => item.id === activeCategory) || state.meta.categories[0];
  activeCategory = category.id;
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    <div class="breadcrumb"><a href="#/">首页</a><span class="sep">/</span><span>场景全案</span></div>
    <div class="page-title-row"><div><h1>场景全案</h1><p>37 类广告设计场景，覆盖文化建设、图文广告、品牌视觉、活动展陈、标识标牌、活动物料、包装与电商新媒体。选择类型即可进入工作台。</p></div><div class="title-actions"><button class="btn ghost" id="catalog-guide">${icon("info", 15)} 怎么选场景</button><a class="btn primary" href="#/studio/culture_wall">${icon("sparkles", 15)} 从文化墙开始</a></div></div>
    ${catalogSection(activeCategory)}
  </div></div>`;
  bindCategoryOnly();
  document.querySelector("#catalog-guide").addEventListener("click", () => navTo("#/guide"));
}

function bindCategoryOnly() {
  document.querySelectorAll("[data-cat]").forEach((button) => button.addEventListener("click", () => {
    activeCategory = button.dataset.cat;
    history.replaceState(null, "", `#/catalog?cat=${activeCategory}`);
    renderCatalog();
  }));
}
