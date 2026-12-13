// 图片转矢量 / 分层。
import { api, esc, icon, toast, download, showImage, fileURL, setBusy, breadcrumb, pageTitle, uploadZone, bindUpload, currentFiles } from "../core.js";

export function renderVector() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "图片转矢量 / 分层" }])}
    ${pageTitle("图片转矢量 / 分层", "上传 PNG / JPG，一键转成 SVG 色块与分层文件。适合把位图标志、贴纸和插画交给制作方，也方便在 Illustrator 里继续改。", `<a class="btn ghost" href="#/tools">${icon("tools", 15)} 图片工具箱</a><a class="btn ghost" href="#/studio/logo">${icon("brand", 15)} 做 LOGO</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>上传与设置</h2><span>SVG 1.1</span></div>
        <form class="panel-body" id="vector-form">
          ${uploadZone("vector-file", "上传一张图片", "对比越清晰，色块越干净 · 最大 15MB")}
          <div class="upload-preview" id="vector-preview"></div>
          <div class="two-fields" style="margin-top:14px">
            <label class="field"><span>处理模式</span><select name="mode"><option value="layers">色块 + 分层</option><option value="line">线稿描摹</option></select></label>
            <label class="field"><span>颜色数量</span><select name="colors"><option value="4">4 色</option><option value="6">6 色</option><option value="8" selected>8 色</option><option value="10">10 色</option><option value="12">12 色</option></select></label>
          </div>
          <button class="btn primary block" type="submit">${icon("vector", 16)} 开始矢量化</button>
          <div class="alert blue">${icon("info", 15)}<span>分层按主色从多到少排序，每个色层都可单独下载 SVG；文字会被转成路径。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>矢量结果</h2><span id="vector-count">等待上传</span></div>
        <div id="vector-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("vector", 24)}</div><div><b>位图 → 可编辑路径</b><br/>上传标志、贴纸或扁平插画，效果最好。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindUpload("vector-file", "vector-preview");
  const form = document.querySelector("#vector-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = currentFiles("vector-file");
    if (!files.length) { toast("先上传一张图片"); return; }
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    formData.append("file", files[0]);
    formData.append("mode", form.querySelector('[name="mode"]').value);
    formData.append("colors", form.querySelector('[name="colors"]').value);
    setBusy(submit, true, "正在提取路径…");
    try {
      const result = await api.form("/api/vectorize", formData);
      paintVector(result);
      toast("矢量化完成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function paintVector(result) {
  const box = document.querySelector("#vector-result");
  document.querySelector("#vector-count").textContent = `${result.paths} 条路径 · ${result.mode === "line" ? "线稿" : (result.layers?.length || 0) + " 个色层"}`;
  const layers = result.layers || [];
  box.innerHTML = `
    <div class="result-single" style="padding-bottom:6px"><img src="${fileURL(result.svg)}" alt="SVG 预览" style="max-height:380px" data-preview="${esc(result.svg)}"/>
      <div class="rs-meta">${result.mode === "line" ? "线稿 SVG" : "分层色块 SVG"} · 点击可放大</div>
      <div class="download-row"><button data-download="${esc(result.svg)}">${icon("download", 14)} 下载 SVG</button><button id="copy-svg">${icon("copy", 14)} 复制地址</button></div>
    </div>
    ${result.colors?.length ? `<div class="palette-row">${result.colors.map((color) => `<span class="palette-chip"><i style="background:${esc(color)}"></i>${esc(color)}</span>`).join("")}</div>` : ""}
    ${layers.length ? `<div class="layer-list">${layers.map((layer) => `<div class="layer-row"><span class="layer-swatch" style="background:${esc(layer.color)}"></span><span><b>${esc(layer.color)}</b> · ${layer.paths} 条路径</span><span style="margin-left:auto;color:#93a0b4">${layer.area.toLocaleString()} px</span><a class="layer-svg" href="${esc(layer.svg)}" download>下载 SVG</a></div>`).join("")}</div>` : ""}
    <div style="padding:0 18px 18px"><div class="alert blue">${icon("info", 15)}<span>SVG 坐标已按预览尺寸缩放；如需高精度印刷，建议在 AI 中用原图尺寸重新描摹。</span></div></div>`;
  box.querySelector("[data-preview]")?.addEventListener("click", (event) => showImage(event.target.dataset.preview));
  box.querySelector("[data-download]")?.addEventListener("click", (event) => download(event.target.closest("[data-download]").dataset.download, "岚坊-矢量.svg"));
  document.querySelector("#copy-svg")?.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(location.origin + result.svg); toast("SVG 地址已复制"); }
    catch { toast(location.origin + result.svg); }
  });
}
