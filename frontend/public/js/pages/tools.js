// AI 实用工具：26 种图片处理能力。
import { api, esc, icon, state, toast, download, showImage, fileURL, setBusy, breadcrumb, pageTitle, uploadZone, bindUpload, currentFiles, TOOL_ICONS } from "../core.js";

let activeGroup = "edit";
let activeTool = "remove_bg";

const OPTION_HTML = {
  color: `<label class="field"><span>目标颜色</span><input name="color" type="color" value="#ffffff" style="height:40px;padding:4px"/></label>`,
  resize: `<div class="two-fields"><label class="field"><span>宽度 px</span><input name="width" type="number" min="64" max="4096" value="1080"/></label><label class="field"><span>高度 px</span><input name="height" type="number" min="64" max="4096" value="1080"/></label></div>`,
  fx: `<label class="field"><span>结构特效</span><select name="mode"><option value="emboss">浮雕</option><option value="outline">描边</option><option value="neon">霓虹</option></select></label>`,
  second: `<div class="field"><span>第二张图 <small>用于合成或参考</small></span><label class="upload-zone" for="tool-second" style="min-height:92px"><input id="tool-second" type="file" accept="image/*"/><span><span class="upload-icon">${icon("upload", 17)}</span><strong>上传第二张图</strong><small>可选</small></span></label></div>`,
  collage: `<div class="field"><span>更多图片 <small>最多 4 张</small></span><label class="upload-zone" for="tool-extra" style="min-height:92px"><input id="tool-extra" type="file" accept="image/*" multiple/><span><span class="upload-icon">${icon("collage", 17)}</span><strong>追加 1-3 张图</strong><small>将和第二张一起拼成版面</small></span></label></div>`,
  tryon: `<label class="field"><span>试穿要求</span><input name="instruction" placeholder="如：把衣服换成米白色，保持姿势"/></label>`,
  region: `<label class="field"><span>消除区域</span><select name="region"><option value="">画面中央</option><option value="0.0,0.0,0.3,0.3">左上角</option><option value="0.7,0.0,0.3,0.3">右上角</option><option value="0.0,0.7,1.0,0.3">底部</option><option value="0.0,0.0,1.0,0.18">顶部</option></select></label>`,
  expand: `<label class="field"><span>扩展幅度</span><select name="ratio"><option value="0.1">10%</option><option value="0.2" selected>20%</option><option value="0.35">35%</option><option value="0.5">50%</option></select></label>`,
  upscale: `<label class="field"><span>放大倍数</span><select name="width"><option value="2" selected>2×</option><option value="4">4×</option></select></label>`,
};

function optionsFor(tool) {
  if (tool === "replace_bg") return OPTION_HTML.color + OPTION_HTML.second;
  if (tool === "recolor") return OPTION_HTML.color;
  if (tool === "resize") return OPTION_HTML.resize;
  if (tool === "structure_fx") return OPTION_HTML.fx;
  if (tool === "merge" || tool === "try_on") return OPTION_HTML.second + (tool === "try_on" ? OPTION_HTML.tryon : "");
  if (tool === "collage") return OPTION_HTML.second + OPTION_HTML.collage + `<label class="field"><span>排列</span><select name="width"><option value="2">两列</option></select></label>`;
  if (tool === "erase") return OPTION_HTML.region;
  if (tool === "expand" || tool === "inpaint_blank") return OPTION_HTML.expand;
  if (tool === "upscale") return OPTION_HTML.upscale;
  return "";
}

export function renderTools() {
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  const group = params.get("group");
  const tool = params.get("tool");
  activeGroup = group || "edit";
  const groupData = state.meta.tool_groups.find((item) => item.id === activeGroup) || state.meta.tool_groups[0];
  activeTool = tool && state.meta.tools.some((item) => item.id === tool) ? tool : groupData.tools[0];
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "AI 实用工具" }])}
    ${pageTitle("AI 实用工具", "26 种图片处理能力：抠图换背景、画质修复、智能扩图、AI 消除、多尺寸导出、拼图与商品精修。全部在本机完成，不上传第三方。", `<a class="btn ghost" href="#/vector">${icon("vector", 15)} 矢量分层</a><a class="btn ghost" href="#/upscale">${icon("upscale", 15)} 高清放大</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>图片工具</h2><span id="tool-group-name">${esc(groupData.name)}</span></div>
        <div class="tool-chips" id="tool-groups">${state.meta.tool_groups.map((item) => `<button class="tool-chip ${item.id === activeGroup ? "active" : ""}" data-tool-group="${item.id}">${esc(item.name)}</button>`).join("")}</div>
        <form class="panel-body" id="tool-form" style="padding-top:10px">
          <div class="tool-chips" id="tool-list" style="padding:0;margin-bottom:12px"></div>
          <div class="tool-info" id="tool-info"></div>
          ${uploadZone("tool-file", "上传要处理的图片", "PNG / JPG / WEBP · 最大 15MB")}
          <div class="upload-preview" id="tool-preview"></div>
          <div id="tool-options" style="margin-top:14px"></div>
          <button class="btn primary block" type="submit" style="margin-top:6px">${icon("sparkles", 16)} 开始处理</button>
          <div class="alert">${icon("info", 15)}<span>本地处理不会上传到外部服务；结果仅用于方案沟通，制作前请核对细节。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>处理结果</h2><span id="tool-count">等待操作</span></div>
        <div id="tool-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("tools", 24)}</div><div><b>选择一个工具开始</b><br/>左侧切换分组与工具，上传图片后处理。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindTools();
}

function paintTools() {
  const group = state.meta.tool_groups.find((item) => item.id === activeGroup) || state.meta.tool_groups[0];
  document.querySelectorAll("[data-tool-group]").forEach((button) => button.classList.toggle("active", button.dataset.toolGroup === activeGroup));
  document.querySelector("#tool-group-name").textContent = group.name;
  const list = document.querySelector("#tool-list");
  list.innerHTML = group.tools.map((id) => {
    const tool = state.meta.tools.find((item) => item.id === id);
    return `<button type="button" class="tool-chip ${id === activeTool ? "active" : ""}" data-tool="${id}">${esc(tool?.name || id)}</button>`;
  }).join("");
  list.querySelectorAll("[data-tool]").forEach((button) => button.addEventListener("click", () => {
    activeTool = button.dataset.tool;
    paintTools();
    paintToolInfo();
  }));
  paintToolInfo();
}

function paintToolInfo() {
  const tool = state.meta.tools.find((item) => item.id === activeTool);
  const group = state.meta.tool_groups.find((item) => item.id === activeGroup);
  document.querySelector("#tool-info").innerHTML = `<span class="ti-ico" style="background:${group?.accent || "#e6f0ff"}22;color:${group?.accent || "#2f6fe8"}">${icon(TOOL_ICONS[group?.id] || "tools", 18)}</span><div><strong>${esc(tool?.name || activeTool)}</strong><small>${esc(tool?.hint || "按提示上传图片并处理")}</small></div>`;
  document.querySelector("#tool-options").innerHTML = optionsFor(activeTool);
}

function bindTools() {
  bindUpload("tool-file", "tool-preview");
  document.querySelectorAll("[data-tool-group]").forEach((button) => button.addEventListener("click", () => {
    activeGroup = button.dataset.toolGroup;
    const group = state.meta.tool_groups.find((item) => item.id === activeGroup);
    activeTool = group.tools[0];
    history.replaceState(null, "", `#/tools?group=${activeGroup}&tool=${activeTool}`);
    paintTools();
    bindExtraUploads();
  }));
  paintTools();
  bindExtraUploads();
  const form = document.querySelector("#tool-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = currentFiles("tool-file");
    if (!files.length) { toast("先上传一张图片"); return; }
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    formData.append("file", files[0]);
    const second = currentFiles("tool-second")[0];
    if (second) formData.append("second", second);
    if (activeTool === "collage") {
      const extras = currentFiles("tool-extra");
      if (extras[0]) formData.append("third", extras[0]);
      if (extras[1]) formData.append("fourth", extras[1]);
    }
    formData.append("color", form.querySelector('[name="color"]')?.value || "");
    formData.append("width", form.querySelector('[name="width"]')?.value || 0);
    formData.append("height", form.querySelector('[name="height"]')?.value || 0);
    formData.append("mode", form.querySelector('[name="mode"]')?.value || "");
    formData.append("instruction", form.querySelector('[name="instruction"]')?.value || "");
    formData.append("ratio", form.querySelector('[name="ratio"]')?.value || 0);
    formData.append("region", form.querySelector('[name="region"]')?.value || "");
    setBusy(submit, true, "正在处理…");
    try {
      const result = await api.form(`/api/tools/${activeTool}`, formData);
      paintToolResult(result);
      toast("处理完成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function bindExtraUploads() {
  ["tool-second", "tool-extra"].forEach((id) => {
    const input = document.querySelector("#" + id);
    if (!input) return;
    input.addEventListener("change", () => {
      const zone = input.closest(".upload-zone");
      if (!zone) return;
      const count = input.files.length;
      const label = zone.querySelector("strong");
      if (label) label.textContent = count ? `已选择 ${count} 张图 · 点击更换` : "上传第二张图";
    });
  });
}

function paintToolResult(result) {
  const box = document.querySelector("#tool-result");
  const tool = state.meta.tools.find((item) => item.id === activeTool);
  const images = result.images || [];
  document.querySelector("#tool-count").textContent = images.length > 1 ? `${images.length} 张输出` : (result.data ? "分析完成" : "1 张输出");
  let html = "";
  if (images.length > 1) {
    html += `<div class="result-multi">${images.map((item, index) => `<figure><img src="${fileURL(item.image)}" alt="输出 ${index + 1}" data-preview="${esc(item.image)}"/><figcaption><span>${item.width} × ${item.height}</span> · <a href="${esc(item.image)}" download>下载</a></figcaption></figure>`).join("")}</div>`;
    if (result.sizes) html += `<div class="palette-row">${result.sizes.map((size) => `<span class="palette-chip">${esc(size)}</span>`).join("")}</div>`;
  } else if (result.image) {
    html += `<div class="result-single"><img src="${fileURL(result.image)}" alt="处理结果" data-preview="${esc(result.image)}"/><div class="rs-meta">${esc(tool?.name || activeTool)} · ${result.width} × ${result.height}</div><div class="download-row"><button data-download>${icon("download", 14)} 下载 PNG</button></div></div>`;
  }
  if (result.data) {
    const rows = Object.entries(result.data).filter(([key]) => key !== "colors").slice(0, 8);
    html += `<div class="analysis">${rows.map(([key, value]) => `<div class="analysis-row"><span>${esc(key)}</span><b>${esc(typeof value === "object" ? JSON.stringify(value) : String(value))}</b></div>`).join("")}${result.data.colors ? `<div class="palette-row" style="padding:0">${result.data.colors.map((color) => `<span class="palette-chip"><i style="background:${esc(color)}"></i>${esc(color)}</span>`).join("")}</div>` : ""}${result.data.suggestions ? `<div class="alert blue">${icon("info", 15)}<span>${esc(result.data.suggestions)}</span></div>` : ""}</div>`;
  }
  if (!html) html = `<div class="empty">没有返回结果</div>`;
  box.innerHTML = html;
  box.querySelectorAll("[data-preview]").forEach((img) => img.addEventListener("click", () => showImage(img.dataset.preview)));
  box.querySelector("[data-download]")?.addEventListener("click", (event) => download(result.image, `岚坊-${tool?.name || activeTool}.png`));
}
