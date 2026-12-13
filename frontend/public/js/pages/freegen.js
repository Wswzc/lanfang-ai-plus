// 自由创作生图。
import { api, esc, icon, state, toast, download, showImage, fileURL, setBusy, breadcrumb, pageTitle } from "../core.js";

const QUICK = ["国潮风夏日市集海报，红金配色，留出标题位置", "山野花蜜礼盒电商主图，木质桌面，清晨侧光", "未来科技发布会主视觉，蓝紫渐变，几何光效", "咖啡店秋季新品海报，暖棕色调，手写标题"];

export function renderFreegen() {
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  const prompt = params.get("prompt") || state.pendingPrompt || "";
  const ratio = params.get("ratio") || "1:1";
  state.pendingPrompt = "";
  const refs = (state.pendingRefs || []).slice();
  state.pendingRefs = [];
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "文生图" }, { label: "自由创作生图" }])}
    ${pageTitle("自由创作生图", "用一句描述生成可继续修改的视觉稿。未配置图像模型时，使用本地抽象构图与字体排版，适合先定方向和比例。", `<a class="btn ghost" href="#/tools">${icon("tools", 15)} 继续修图</a><a class="btn ghost" href="#/studio/poster">${icon("print", 15)} 做平面提案</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>创作描述</h2><span>1:1 / 4:3 / 3:4 / 16:9</span></div>
        <form class="panel-body" id="freegen-form">
          <label class="field"><span>画面描述 <small>越具体越好</small></span><textarea name="prompt" id="freegen-prompt" maxlength="600" required placeholder="例如：为新开的茶饮店做一张傍晚暖光的门头效果图，品牌名「山岚茶铺」，木格栅与暖白发光字">${esc(prompt)}</textarea></label>
          <label class="field"><span>品牌名 <small>可留空</small></span><input name="brand" maxlength="40" placeholder="会出现在画面文字中"/></label>
          <div class="two-fields">
            <label class="field"><span>画面风格</span><select name="style">${(state.meta.styles || []).map((item) => `<option ${item === "科技" ? "selected" : ""}>${esc(item)}</option>`).join("")}</select></label>
            <label class="field"><span>比例</span><select name="ratio">${state.meta.ratios.filter((item) => item.id !== "smart").map((item) => `<option value="${item.id}" ${item.id === ratio ? "selected" : ""}>${esc(item.name)}</option>`).join("")}</select></label>
          </div>
          <label class="field"><span>生成数量</span><select name="count"><option value="1">1 张</option><option value="2">2 张</option><option value="3">3 张</option><option value="4">4 张</option></select></label>
          <div class="field"><span>参考图 <small>可选，最多 1 张参与构图</small></span>
            <div id="freegen-refs"></div>
            <label class="upload-zone" for="freegen-file" style="min-height:96px;margin-top:8px"><input id="freegen-file" type="file" accept="image/*"/><span><span class="upload-icon">${icon("upload", 18)}</span><strong>添加参考图</strong><small>未接模型时作为画面内的参考小稿</small></span></label>
          </div>
          <button class="btn primary block" type="submit">${icon("sparkles", 16)} 生成图片</button>
          <div class="alert blue">${icon("info", 15)}<span>本地模式会生成抽象构图与文字排版，不代表真实摄影效果；配置图像服务后会优先调用模型。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>生成结果</h2><span id="freegen-count">等待创作</span></div>
        <div id="freegen-results"><div class="empty" style="padding-top:96px"><div class="empty-ico">${icon("image", 24)}</div><div><b>从一个具体场景开始</b><br/>试试这些方向：<br/>${QUICK.map((item) => `<button class="suggestion" data-quick="${esc(item)}" style="margin:5px 3px 0">${esc(item.slice(0, 18))}…</button>`).join("")}</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindFreegen(refs);
}

function bindFreegen(initialRefs) {
  const refs = initialRefs.slice(0, 1);
  const refBox = document.querySelector("#freegen-refs");
  const fileInput = document.querySelector("#freegen-file");
  const paintRefs = () => {
    refBox.innerHTML = refs.map((item, index) => `<div class="tray-file" style="margin:0 0 8px"><img src="${item.data}" alt="参考图"/><span>${esc(item.name).slice(0, 18)}</span><button type="button" data-ref-remove="${index}">×</button></div>`).join("");
    refBox.querySelectorAll("[data-ref-remove]").forEach((button) => button.addEventListener("click", () => { refs.splice(Number(button.dataset.refRemove), 1); paintRefs(); }));
  };
  paintRefs();
  fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => { refs.splice(0, refs.length, { name: file.name, data: reader.result }); paintRefs(); };
    reader.readAsDataURL(file);
  });
  document.querySelectorAll("[data-quick]").forEach((button) => button.addEventListener("click", () => {
    document.querySelector("#freegen-prompt").value = button.dataset.quick;
    document.querySelector("#freegen-prompt").focus();
  }));
  const form = document.querySelector("#freegen-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = form.querySelector('button[type="submit"]');
    const data = Object.fromEntries(new FormData(form));
    data.count = Number(data.count || 1);
    if (refs[0]) data.reference = refs[0].data;
    setBusy(submit, true, "正在生成画面…");
    try {
      const result = await api.post("/api/freegen", data);
      paintFreegenResults(result);
      document.querySelector("#freegen-count").textContent = `${result.items.length} 张 · ${result.items[0].source === "ai" ? "模型生成" : "本地构图"}`;
      toast("图片已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function paintFreegenResults(result) {
  const box = document.querySelector("#freegen-results");
  box.innerHTML = `<div class="result-grid">${result.items.map((item, index) => `<figure class="result-tile">
    <img src="${fileURL(item.image)}" alt="生成结果 ${index + 1}" data-preview="${esc(item.image)}"/>
    <figcaption class="rt-meta"><span>${item.width} × ${item.height} · ${item.source === "ai" ? "AI" : "本地"}</span><button data-save="${esc(item.image)}" data-index="${index}">下载</button></figcaption>
  </figure>`).join("")}</div>${result.warning ? `<div style="padding:0 18px 14px"><div class="alert">${icon("info", 15)}<span>${esc(result.warning)}</span></div></div>` : ""}`;
  box.querySelectorAll("[data-preview]").forEach((img) => img.addEventListener("click", () => showImage(img.dataset.preview)));
  box.querySelectorAll("[data-save]").forEach((button) => button.addEventListener("click", () => download(button.dataset.save, `岚坊-自由生图-${Number(button.dataset.index) + 1}.png`)));
}
