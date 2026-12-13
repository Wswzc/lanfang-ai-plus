// 设计工作台：37 类场景共用一个表单与画布。
import { api, esc, icon, state, navTo, toast, download, showImage, fileURL, setBusy, breadcrumb, pageTitle, featureById, categoryById } from "../core.js";

let lastResult = null;
let selectedVariant = 0;

function featureOptions(current) {
  return state.meta.categories.map((cat) => `<optgroup label="${esc(cat.name)}">${state.meta.features.filter((item) => item.cat === cat.id).map((item) => `<option value="${item.id}" ${item.id === current ? "selected" : ""}>${esc(item.name)}</option>`).join("")}</optgroup>`).join("");
}

function quotePanel() {
  return `<div class="quote-box">
    <h3>材质效果 · 参考报价 <span class="tag blue">区间</span></h3>
    <div class="two-fields">
      <label class="field"><span>面积（㎡）</span><input id="quote-area" type="number" min="0.2" max="500" step="0.1" value="6"/></label>
      <label class="field"><span>工艺</span><select id="quote-material">${(state.meta.materials || []).map((item) => `<option>${esc(item)}</option>`).join("")}</select></label>
    </div>
    <div class="two-fields">
      <label class="field"><span>复杂度</span><select id="quote-complexity"><option>简单</option><option selected>标准</option><option>复杂</option></select></label>
      <label class="field"><span>安装</span><select id="quote-install"><option value="1" selected>含安装</option><option value="0">只做制作</option></select></label>
    </div>
    <button class="btn ghost block" id="quote-run" type="button">${icon("chart", 15)} 计算参考区间</button>
    <div id="quote-result"></div>
    <div class="alert">${icon("info", 15)}<span>报价为参考区间，不含物业审批、吊装、夜间施工与特殊工艺。</span></div>
  </div>`;
}

export function renderStudio(featureId) {
  const feature = featureById(featureId);
  if (!feature) { navTo("#/catalog"); return; }
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  const sample = feature.sample || {};
  const prefill = {
    brand: params.get("brand") ?? sample.brand ?? "",
    industry: params.get("industry") ?? sample.industry ?? "",
    style: params.get("style") ?? sample.style ?? "新中式",
    material: params.get("material") ?? sample.material ?? "",
    subtitle: params.get("subtitle") ?? sample.subtitle ?? "",
    mood: params.get("mood") ?? sample.mood ?? "",
    extra: params.get("extra") ?? (state.pendingPrompt || sample.extra || ""),
    ratio: params.get("ratio") ?? "smart",
  };
  state.pendingPrompt = "";
  const cat = categoryById(feature.cat);
  const ratio = params.get("ratio") || "smart";
  const view = document.querySelector("#view");
  view.innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "场景全案", href: "#/catalog" }, { label: cat?.name || "设计" }, { label: feature.name }])}
    ${pageTitle(`${esc(feature.name)}<span class="tag blue" style="margin-left:10px;vertical-align:middle">${feature.size[0]} × ${feature.size[1]}</span>`, esc(feature.desc) + "。填写 brief 后生成可继续修改的提案方向，文字由字体绘制，尺寸和工艺可在制作前调整。", `<button class="btn ghost" id="copy-brief">${icon("copy", 15)} 复制 brief</button><a class="btn ghost" href="#/cases">${icon("grid", 15)} 看案例</a>`)}
    <div class="studio-layout">
      <section class="panel studio-form">
        <div class="panel-head"><h2>提案信息</h2><span>${esc(feature.name)} · 01</span></div>
        <form class="form-body" id="studio-form">
          <label class="field"><span>设计类型</span><select name="scene">${featureOptions(feature.id)}</select></label>
          <label class="field"><span>品牌 / 项目名称</span><input name="brand" maxlength="80" placeholder="例如：山岚茶铺" value="${esc(prefill.brand)}" required/></label>
          <div class="two-fields">
            <label class="field"><span>所属行业</span><select name="industry"><option value="">选择行业</option>${(state.meta.industries || []).map((item) => `<option ${item === prefill.industry ? "selected" : ""}>${esc(item)}</option>`).join("")}</select></label>
            <label class="field"><span>视觉风格</span><select name="style">${(state.meta.styles || []).map((item) => `<option ${item === prefill.style ? "selected" : ""}>${esc(item)}</option>`).join("")}</select></label>
          </div>
          <label class="field"><span>材料 / 工艺方向</span><select name="material"><option value="">按场景选择</option>${(state.meta.materials || []).map((item) => `<option ${item === prefill.material ? "selected" : ""}>${esc(item)}</option>`).join("")}</select></label>
          <div class="two-fields">
            <label class="field"><span>副标题</span><input name="subtitle" maxlength="120" placeholder="一句品牌短语" value="${esc(prefill.subtitle)}"/></label>
            <label class="field"><span>画面氛围</span><input name="mood" placeholder="如：傍晚暖光" value="${esc(prefill.mood)}"/></label>
          </div>
          <label class="field"><span>补充说明 <small>希望画面出现什么</small></span><textarea name="extra" maxlength="600" placeholder="如：木格栅、暖白字，入口保持明亮">${esc(prefill.extra)}</textarea></label>
          <div class="two-fields">
            <label class="field"><span>输出比例</span><select name="ratio">${(state.meta.ratios || []).map((item) => `<option value="${item.id}" ${item.id === prefill.ratio ? "selected" : ""}>${esc(item.name)}</option>`).join("")}</select></label>
            <label class="field"><span>提案数量</span><select name="variants"><option value="3">3 个方向</option><option value="1">1 个方向</option><option value="2">2 个方向</option><option value="4">4 个方向</option></select></label>
          </div>
          <label class="check-row"><input name="use_ai" type="checkbox"/><span>使用 AI 生成首张视觉</span><small>${state.providerReady ? "图像服务已连接" : "未配置密钥时使用本地渲染"}</small></label>
          <button class="btn primary block" type="submit">${icon("sparkles", 16)} 生成设计提案</button>
        </form>
        ${["culture_wall", "relief_wall", "storefront"].includes(feature.id) ? quotePanel() : ""}
      </section>
      <section class="panel canvas-panel">
        <div class="canvas-head"><div><strong>画布预览</strong><small>生成的方向会保存到最近作品</small></div><div class="canvas-actions" id="studio-actions"></div></div>
        <div class="canvas-area" id="studio-canvas"><div class="empty"><div class="empty-ico">${icon("sparkles", 24)}</div><div><b>画布已经准备好了</b><br/>填写左侧 brief，点击生成提案。你可以切换不同方向，并下载喜欢的版本。</div></div></div>
        <div id="studio-variants"></div>
        <div id="studio-warning"></div>
        <div id="studio-prompt"></div>
      </section>
    </div>
    <div class="related-row">${state.meta.features.filter((item) => item.cat === feature.cat && item.id !== feature.id).slice(0, 4).map((item) => `<a class="related-card" href="#/studio/${item.id}"><img src="/api/showcase/${item.id}.png?width=360" alt="${esc(item.name)}" loading="lazy"/><span>${esc(item.name)} · 换一个方向</span></a>`).join("")}</div>
  </div></div>`;
  bindStudio(feature, prefill, ratio);
}

function bindStudio(feature, prefill, ratio) {
  const form = document.querySelector("#studio-form");
  form.querySelector('[name="scene"]').addEventListener("change", (event) => {
    navTo(`#/studio/${event.target.value}`);
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector('button[type="submit"]');
    const data = Object.fromEntries(new FormData(form));
    data.use_ai = !!form.querySelector('[name="use_ai"]').checked;
    data.variants = Number(data.variants || 3);
    setBusy(button, true, "正在绘制提案…");
    try {
      const result = await api.post("/api/design/generate", data);
      lastResult = result;
      selectedVariant = 0;
      paintResult(result, feature);
      const { loadHistory } = await import("../core.js");
      await loadHistory();
      toast(result.warning ? "已用本地提案渲染完成" : "提案已生成");
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(button, false);
    }
  });
  document.querySelector("#copy-brief")?.addEventListener("click", async () => {
    const data = Object.fromEntries(new FormData(form));
    try { await navigator.clipboard.writeText(JSON.stringify(data, null, 2)); toast("brief 已复制为 JSON"); }
    catch { toast("复制失败，请手动选择"); }
  });
  const quoteButton = document.querySelector("#quote-run");
  if (quoteButton) quoteButton.addEventListener("click", runQuote);
}

function paintResult(result, feature) {
  const items = result.items || [];
  if (!items.length) return;
  const canvas = document.querySelector("#studio-canvas");
  const actions = document.querySelector("#studio-actions");
  const variants = document.querySelector("#studio-variants");
  const promptBox = document.querySelector("#studio-prompt");
  const warning = document.querySelector("#studio-warning");
  const paintSelected = () => {
    const item = items[selectedVariant];
    canvas.innerHTML = `<img class="canvas-image" src="${fileURL(item.image)}" alt="${esc(feature.name)} 提案 ${selectedVariant + 1}"/>`;
    canvas.querySelector("img").addEventListener("click", () => showImage(item.image));
    actions.innerHTML = `<button class="btn ghost small" id="studio-download">${icon("download", 14)} 下载 PNG</button><button class="btn soft small" id="studio-again">${icon("refresh", 14)} 再生成一版</button>`;
    document.querySelector("#studio-download").addEventListener("click", () => download(item.image, `岚坊-${feature.name}-${selectedVariant + 1}.png`));
    document.querySelector("#studio-again").addEventListener("click", () => document.querySelector("#studio-form")?.requestSubmit());
    variants.querySelectorAll("[data-variant]").forEach((node) => node.classList.toggle("active", Number(node.dataset.variant) === selectedVariant));
  };
  variants.innerHTML = items.length > 1 ? `<div class="variants">${items.map((item, index) => `<button type="button" class="variant ${index === 0 ? "active" : ""}" data-variant="${index}"><img src="${fileURL(item.image)}" alt="方向 ${index + 1}"/><span>方向 0${index + 1} · ${item.width} × ${item.height}</span></button>`).join("")}</div>` : "";
  variants.querySelectorAll("[data-variant]").forEach((node) => node.addEventListener("click", () => {
    selectedVariant = Number(node.dataset.variant);
    paintSelected();
  }));
  warning.innerHTML = result.warning ? `<div style="padding:12px 18px 0"><div class="alert">${icon("info", 15)}<span>${esc(result.warning)}</span></div></div>` : "";
  promptBox.innerHTML = `<div class="prompt-box"><b>生成 brief</b>${esc(result.prompt || "")}</div>`;
  paintSelected();
  loadRecentThumb();
}

async function runQuote() {
  const button = document.querySelector("#quote-run");
  const area = Number(document.querySelector("#quote-area").value || 0);
  const material = document.querySelector("#quote-material").value;
  const complexity = document.querySelector("#quote-complexity").value;
  const install = document.querySelector("#quote-install").value === "1";
  if (!area) { toast("先填面积"); return; }
  setBusy(button, true, "计算中…");
  try {
    const data = await api.post("/api/design/quote", { area, material, complexity, install });
    document.querySelector("#quote-result").innerHTML = `<div class="quote-result">
      <div class="quote-price"><span>参考区间</span><strong>¥ ${data.low.toLocaleString()} - ${data.high.toLocaleString()}</strong></div>
      <div class="quote-price"><span>材料单价</span><strong>¥ ${data.unit}/㎡</strong></div>
      <div class="quote-lines">${data.breakdown.map((row) => `<div class="quote-line"><span>${esc(row.name)}</span><b>¥ ${row.value.toLocaleString()}</b></div>`).join("")}</div>
    </div>`;
  } catch (error) {
    toast(error.message);
  } finally {
    setBusy(button, false);
  }
}

function loadRecentThumb() {
  import("../core.js").then(({ state: shared }) => {
    const recent = shared.history?.[0];
    if (recent) shared.lastDesign = recent;
  });
}
