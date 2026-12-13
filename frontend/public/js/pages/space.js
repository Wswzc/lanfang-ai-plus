// 平面转空间、店铺装修与 3D 高度场。
import { api, esc, icon, state, toast, download, showImage, fileURL, setBusy, breadcrumb, pageTitle, uploadZone, bindUpload, currentFiles } from "../core.js";

export function renderSpace() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "平面转空间" }])}
    ${pageTitle("平面转空间", "上传一张平面设计稿，套进大堂、走廊、展厅或店面，快速看比例和氛围。适合先和客户确认方向，再进入精细效果图。", `<a class="btn ghost" href="#/studio/culture_wall">${icon("wall", 15)} 文化墙工作台</a><a class="btn ghost" href="#/store">${icon("store", 15)} 店铺装修</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>上传与选择</h2><span>空间合成</span></div>
        <form class="panel-body" id="space-form">
          ${uploadZone("space-file", "上传平面设计稿", "建议正面平整的图片，PNG / JPG")}
          <div class="upload-preview" id="space-preview"></div>
          <label class="field" style="margin-top:14px"><span>空间类型</span><select name="space">${(state.meta.spaces || []).map((item) => `<option value="${item.id}">${esc(item.name)}</option>`).join("")}</select></label>
          <label class="field"><span>光线</span><select name="lighting">${(state.meta.lightings || []).map((item) => `<option value="${item.id}">${esc(item.name)}</option>`).join("")}</select></label>
          <button class="btn primary block" type="submit">${icon("cube", 16)} 合成空间预览</button>
          <div class="alert blue">${icon("info", 15)}<span>合成结果用于确定比例与视线，不替代现场测量和施工图。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>空间效果</h2><span id="space-meta">等待上传</span></div>
        <div id="space-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("wall", 24)}</div><div><b>把设计放回空间里</b><br/>上传画面后选择大堂、店面或展厅。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindUpload("space-file", "space-preview");
  const form = document.querySelector("#space-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = currentFiles("space-file");
    if (!files.length) { toast("先上传一张平面稿"); return; }
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    formData.append("file", files[0]);
    formData.append("space", form.querySelector('[name="space"]').value);
    formData.append("lighting", form.querySelector('[name="lighting"]').value);
    setBusy(submit, true, "正在合成…");
    try {
      const result = await api.form("/api/space/compose", formData);
      paintSimpleResult("space", result, "空间预览", "岚坊-空间预览.png");
      toast("空间预览已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

export function renderStore() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "店铺一键装修" }])}
    ${pageTitle("店铺一键装修", "上传店铺户型图或直接选业态，生成一张带品牌招牌、吧台、货架与灯光的装修效果示意。", `<a class="btn ghost" href="#/model3d">${icon("cube", 15)} 转 3D 模型</a><a class="btn ghost" href="#/studio/storefront">${icon("store", 15)} 门头招牌</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>店铺信息</h2><span>可选户型图</span></div>
        <form class="panel-body" id="store-form">
          ${uploadZone("store-file", "上传店铺户型图（可选）", "户型图会作为缩略参考放进画面")}
          <div class="upload-preview" id="store-preview"></div>
          <label class="field" style="margin-top:14px"><span>品牌名</span><input name="brand" maxlength="16" value="山岚茶铺" required/></label>
          <div class="two-fields">
            <label class="field"><span>业态 / 风格</span><select name="style"><option>奶茶</option><option>咖啡</option><option>服装</option><option>便利店</option><option>餐饮</option><option>药妆</option></select></label>
            <label class="field"><span>行业</span><select name="industry">${(state.meta.industries || []).map((item) => `<option ${item === "餐饮" ? "selected" : ""}>${esc(item)}</option>`).join("")}</select></label>
          </div>
          <label class="field"><span>补充要求</span><textarea name="extra" placeholder="如：原木吧台、暖色灯光、入口留出拍照位">原木吧台、暖色灯光、入口留出拍照位</textarea></label>
          <label class="check-row"><input type="checkbox" name="use_ai"/><span>用图像模型增强真实感</span><small>${state.providerReady ? "服务已连接" : "未配置时用本地渲染"}</small></label>
          <button class="btn primary block" type="submit">${icon("store", 16)} 生成装修效果图</button>
          <div class="alert blue">${icon("info", 15)}<span>效果图为方向示意，柜体尺寸、消防与水电需由施工方现场确认。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>装修效果</h2><span id="store-meta">等待生成</span></div>
        <div id="store-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("store", 24)}</div><div><b>先看空间关系</b><br/>招牌、吧台、货架与座位一次排清。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindUpload("store-file", "store-preview");
  const form = document.querySelector("#store-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    const files = currentFiles("store-file");
    if (files[0]) formData.append("file", files[0]);
    formData.append("brand", form.querySelector('[name="brand"]').value);
    formData.append("style", form.querySelector('[name="style"]').value);
    formData.append("industry", form.querySelector('[name="industry"]').value);
    formData.append("extra", form.querySelector('[name="extra"]').value);
    formData.append("use_ai", form.querySelector('[name="use_ai"]').checked ? "true" : "false");
    setBusy(submit, true, "正在布置空间…");
    try {
      const result = await api.form("/api/store/render", formData);
      paintSimpleResult("store", result, "店铺装修效果", "岚坊-店铺装修.png");
      document.querySelector("#store-meta").textContent = `${result.width} × ${result.height} · ${result.source === "ai" ? "AI 增强" : "本地渲染"}`;
      toast("装修效果图已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

export function renderModel3D() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "效果图转 3D 模型" }])}
    ${pageTitle("效果图转 3D 模型", "把文化墙、景观小品、门头或展台的效果图转成高度场预览，并导出 OBJ + MTL + 贴图，可直接导入 Blender、C4D 或 3ds Max 查看体块关系。", `<a class="btn ghost" href="#/space">${icon("wall", 15)} 平面转空间</a><a class="btn ghost" href="#/studio/relief_wall">${icon("sparkles", 15)} 做浮雕墙</a>`)}
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>上传与参数</h2><span>OBJ 导出</span></div>
        <form class="panel-body" id="model-form">
          ${uploadZone("model-file", "上传空间效果图", "正面、明暗层次清楚的图片效果最好")}
          <div class="upload-preview" id="model-preview"></div>
          <label class="field" style="margin-top:14px"><span>模型名称 / 品牌</span><input name="brand" maxlength="30" placeholder="例如：云栖书院"/></label>
          <label class="field"><span>起伏强度 <small>0.4 - 1.8</small></span><input name="strength" type="range" min="0.4" max="1.8" step="0.1" value="1"/></label>
          <button class="btn primary block" type="submit">${icon("cube", 16)} 生成 3D 预览与 OBJ</button>
          <div class="alert">${icon("info", 15)}<span>高度由画面明暗估算，适合快速看体块，不替代精细建模与结构尺寸。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>模型预览</h2><span id="model-meta">等待上传</span></div>
        <div id="model-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("cube", 24)}</div><div><b>从效果图到可旋转的体块</b><br/>导出后可在三维软件里查看网格与贴图。</div></div></div>
      </section>
    </div>
  </div></div>`;
  bindUpload("model-file", "model-preview");
  const form = document.querySelector("#model-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const files = currentFiles("model-file");
    if (!files.length) { toast("先上传一张效果图"); return; }
    const submit = form.querySelector('button[type="submit"]');
    const formData = new FormData();
    formData.append("file", files[0]);
    formData.append("brand", form.querySelector('[name="brand"]').value);
    formData.append("strength", form.querySelector('[name="strength"]').value);
    setBusy(submit, true, "正在生成模型…");
    try {
      const result = await api.form("/api/model3d", formData);
      document.querySelector("#model-meta").textContent = "OBJ / MTL / 贴图";
      document.querySelector("#model-result").innerHTML = `<div class="result-single"><img src="${fileURL(result.preview)}" alt="3D 预览" data-preview="${esc(result.preview)}"/><div class="rs-meta">高度场预览 · 点击放大</div><div class="download-row"><a href="${esc(result.obj)}" download>${icon("download", 14)} 下载 OBJ</a><a href="${esc(result.mtl)}" download>${icon("download", 14)} MTL</a><a href="${esc(result.texture)}" download>${icon("download", 14)} 贴图 PNG</a></div><div class="alert blue" style="margin-top:14px;text-align:left">${icon("info", 15)}<span>${esc(result.note)}</span></div></div>`;
      document.querySelector("#model-result [data-preview]").addEventListener("click", (event) => showImage(event.target.dataset.preview));
      toast("3D 模型已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function paintSimpleResult(prefix, result, title, filename) {
  const box = document.querySelector(`#${prefix}-result`);
  const meta = document.querySelector(`#${prefix}-meta`);
  if (meta) meta.textContent = `${result.width} × ${result.height}`;
  box.innerHTML = `<div class="result-single"><img src="${fileURL(result.image)}" alt="${esc(title)}" data-preview="${esc(result.image)}"/><div class="rs-meta">${esc(title)} · ${result.width} × ${result.height}</div><div class="download-row"><button id="${prefix}-download">${icon("download", 14)} 下载 PNG</button></div></div>`;
  box.querySelector("[data-preview]").addEventListener("click", (event) => showImage(event.target.dataset.preview));
  box.querySelector(`#${prefix}-download`).addEventListener("click", () => download(result.image, filename));
}
