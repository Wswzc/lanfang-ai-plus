// 图片转高清。
import { api, esc, icon, toast, download, setBusy, breadcrumb, pageTitle, uploadZone, bindUpload, currentFiles } from "../core.js";

export function renderUpscale() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "图片转高清" }])}
    ${pageTitle("图片转高清", "2× / 4× 超分放大与边缘锐化，适合处理客户发来的低清照片、旧图和截图。配置超分服务后会优先调用模型，否则在本机完成。", `<a class="btn ghost" href="#/tools">${icon("tools", 15)} 更多修复</a><a class="btn ghost" href="#/studio/poster">${icon("print", 15)} 做海报</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>上传与放大</h2><span>最大 4096px</span></div>
        <form class="panel-body" id="upscale-form">
          ${uploadZone("upscale-file", "上传模糊或低清图片", "PNG / JPG / WEBP · 建议原图不超过 15MB")}
          <div class="upload-preview" id="upscale-preview"></div>
          <div class="two-fields" style="margin-top:14px">
            <label class="field"><span>放大倍数</span><select name="scale"><option value="2" selected>2×</option><option value="4">4×</option></select></label>
            <label class="field"><span>处理方式</span><select disabled><option>${state.providerReady ? "本地 + 可选模型" : "本地边缘锐化"}</option></select></label>
          </div>
          <button class="btn primary block" type="submit">${icon("upscale", 16)} 开始放大</button>
          <div class="alert">${icon("info", 15)}<span>放大不会凭空增加真实细节；文字类图片建议同时保留原始矢量或源文件。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>对比预览</h2><span id="upscale-meta">等待上传</span></div>
        <div id="upscale-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("upscale", 24)}</div><div><b>拖动滑杆对比</b><br/>左侧原图，右侧为放大后的结果。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindUpload("upscale-file", "upscale-preview");
  const form = document.querySelector("#upscale-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = currentFiles("upscale-file");
    if (!files.length) { toast("先上传一张图片"); return; }
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    formData.append("file", files[0]);
    formData.append("scale", form.querySelector('[name="scale"]').value);
    setBusy(submit, true, "正在放大…");
    try {
      const result = await api.form("/api/upscale", formData);
      paintUpscale(result, files[0]);
      toast("高清处理完成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function paintUpscale(result, file) {
  const original = URL.createObjectURL(file);
  const box = document.querySelector("#upscale-result");
  document.querySelector("#upscale-meta").textContent = `${result.original.width}×${result.original.height} → ${result.width}×${result.height}`;
  box.innerHTML = `<div style="padding:18px">
    <div class="compare">
      <img src="${original}" alt="原图"/>
      <img class="after" src="${result.image}" alt="高清结果" style="clip-path:inset(0 0 0 50%)"/>
      <span class="divider" style="left:50%"></span>
      <span class="badge left">原图</span><span class="badge right">高清 ${result.source === "ai" ? "AI" : "本地"}</span>
      <input type="range" min="0" max="100" value="50" aria-label="对比滑杆"/>
    </div>
    <div class="download-row"><button id="upscale-download">${icon("download", 14)} 下载 PNG</button><span class="tag ${result.source === "ai" ? "green" : "blue"}">${result.source === "ai" ? "超分模型" : "本地处理"}</span></div>
    <div class="alert blue" style="margin-top:14px">${icon("info", 15)}<span>输出尺寸 ${result.width} × ${result.height}，可用于屏幕预览与常规印刷打样；大幅面输出请确认有效分辨率。</span></div>
  </div>`;
  const slider = box.querySelector("input[type=range]");
  const after = box.querySelector(".after");
  const divider = box.querySelector(".divider");
  slider.addEventListener("input", () => {
    after.style.clipPath = `inset(0 0 0 ${slider.value}%)`;
    divider.style.left = slider.value + "%";
  });
  box.querySelector("#upscale-download").addEventListener("click", () => download(result.image, "岚坊-高清.png"));
}
