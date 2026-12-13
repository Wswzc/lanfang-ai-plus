// 案例库、工作台、教程与 404。
import { api, esc, icon, state, loadHistory, historyKind, fileURL, showImage, toast, breadcrumb, pageTitle, fmtDate } from "../core.js";

export function renderCases() {
  const cases = state.cases || [];
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "案例库" }])}
    ${pageTitle("案例库", "以下均为本地生成的虚构提案，用于展示版式和场景差异。点击任意案例，会带着 brief 进入对应的工作台继续修改。", `<a class="btn ghost" href="#/catalog">${icon("grid", 15)} 全部场景</a><a class="btn primary" href="#/studio/culture_wall">${icon("sparkles", 15)} 做一版自己的</a>`)}
    <div class="case-grid">${cases.map((item) => `<article class="case-card" data-case="${esc(item.id)}">
      <div class="case-img"><img src="${item.preview}" alt="${esc(item.title)}" loading="lazy"/></div>
      <div class="case-body"><h3>${esc(item.title)}</h3><p>${esc(item.description)}</p><div style="display:flex;justify-content:space-between;align-items:center"><span class="tag blue">${esc(item.industry)}</span><span style="font-size:11px;color:#165dff">做同款 →</span></div></div>
    </article>`).join("")}</div>
  </div></div>`;
  document.querySelectorAll("[data-case]").forEach((card) => card.addEventListener("click", () => {
    const item = cases.find((row) => row.id === card.dataset.case);
    if (!item) return;
    const params = new URLSearchParams({
      brand: item.brand, industry: item.industry || "", style: item.style || "", material: item.material || "",
      mood: item.mood || "", subtitle: item.subtitle || "", extra: item.extra || "",
    });
    location.hash = `#/studio/${item.scene}?${params.toString()}`;
  }));
}

export async function renderWorkspace() {
  await loadHistory();
  const total = state.history.length;
  const images = state.history.filter((item) => item.image && String(item.image).startsWith("/outputs/")).length;
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "工作台" }])}
    <section class="workspace-hero"><h1>欢迎回到岚坊 AI+</h1><p>所有生成结果都保存在本地。选择一个场景继续做方案，或从最近作品里找回上次的方向。</p>
      <div class="quick-actions">
        <a class="quick-action" href="#/studio/culture_wall"><strong>文化墙提案</strong><small>效果图 + 材质报价</small></a>
        <a class="quick-action" href="#/freegen"><strong>自由创作生图</strong><small>一句话出视觉方向</small></a>
        <a class="quick-action" href="#/tools"><strong>图片工具箱</strong><small>26 种处理能力</small></a>
        <a class="quick-action" href="#/agent"><strong>AI 技能助手</strong><small>设计、文案、获客</small></a>
      </div>
    </section>
    <div class="page-title-row"><div><h1 style="font-size:22px">最近作品</h1><p>共 ${total} 条记录，其中 ${images} 张图片可直接预览与下载。</p></div><div class="title-actions"><button class="btn ghost" id="refresh-history">${icon("refresh", 15)} 刷新</button><a class="btn ghost" href="#/guide">${icon("info", 15)} 使用说明</a></div></div>
    ${total ? `<div class="history-grid">${state.history.map((item) => historyCard(item)).join("")}</div>` : `<div class="empty panel" style="padding:70px 20px"><div class="empty-ico">${icon("clock", 24)}</div><div><b>还没有作品</b><br/>从文化墙或自由创作生图开始，生成结果会自动出现在这里。</div><div style="margin-top:14px"><a class="btn primary" href="#/studio/culture_wall">开始第一版</a></div></div>`}
    <div style="height:26px"></div>
  </div></div>`;
  document.querySelector("#refresh-history")?.addEventListener("click", async () => {
    await loadHistory();
    renderWorkspace();
    toast("已刷新本地作品");
  });
  document.querySelectorAll("[data-preview]").forEach((node) => node.addEventListener("click", () => showImage(node.dataset.preview)));
  document.querySelectorAll("[data-download]").forEach((button) => button.addEventListener("click", () => {
    const link = document.createElement("a");
    link.href = button.dataset.download;
    link.download = "岚坊作品";
    link.click();
  }));
}

function historyCard(item) {
  const image = item.image && String(item.image).startsWith("/outputs/") ? item.image : "";
  const title = item.brand || item.tool || historyKind(item.kind);
  return `<article class="history-card">
    <div class="hc-img">${image ? `<img src="${fileURL(image)}" alt="${esc(title)}" data-preview="${esc(image)}"/>` : `<div class="empty" style="padding:34px 10px"><div class="empty-ico" style="width:38px;height:38px;font-size:17px">${icon("sparkles", 18)}</div><small>文字内容</small></div>`}</div>
    <div class="hc-body"><div style="min-width:0"><strong>${esc(title)}</strong><small>${esc(fmtDate(item.time))}</small></div><span class="hc-kind">${esc(historyKind(item.kind))}</span></div>
  </article>`;
}

export function renderGuide() {
  const steps = state.meta.guide;
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "操作教程" }])}
    ${pageTitle("操作教程", "新手四步走：选场景、填 brief、挑方向、下载复核。也可以直接问 AI 助手，让它调用平台工具帮你完成。", `<a class="btn ghost" href="#/agent">${icon("chat", 15)} 问 AI 助手</a><a class="btn primary" href="#/studio/culture_wall">${icon("sparkles", 15)} 开始第一版</a>`)}
    <div class="steps-grid" style="margin-bottom:22px">${steps.map((step) => `<article class="step-card"><b>${esc(step.step)}</b><h3>${esc(step.title)}</h3><p>${esc(step.body)}</p></article>`).join("")}</div>
    <div class="two-fields" style="align-items:start;gap:22px">
      <section class="panel"><div class="panel-head"><h2>常用入口</h2><span>按任务选择</span></div><div class="panel-body">
        <div class="platform-list">
          <div class="platform-row"><b>做空间方案</b><span>文化墙、浮雕墙、门头、景观小品 → 设计工作台；平面稿可再叠进空间看比例。</span></div>
          <div class="platform-row"><b>做平面物料</b><span>海报、名片、菜单、画册、易拉宝、包装与电商图，共 37 类模板。</span></div>
          <div class="platform-row"><b>处理图片</b><span>抠图换背景、高清放大、智能扩图、消除、多尺寸、拼图与配色提取。</span></div>
          <div class="platform-row"><b>做视频</b><span>数字人、爆款复刻、首尾帧动画、直播切片，先出分镜与 GIF 预览。</span></div>
          <div class="platform-row"><b>做获客</b><span>GEO 内容包、本地获客计划与营销文案，只使用可核实信息。</span></div>
        </div>
      </div></section>
      <section class="panel"><div class="panel-head"><h2>常见问题</h2><span>制作前检查</span></div><div class="panel-body guide-faq">
        <details><summary>生成的文字可以直接印刷吗？</summary><p>预览里的文字由字体绘制，适合方向沟通。正式制作前请在 AI / PS 中换成品牌指定字体，并核对字号、出血和最小可读尺寸。</p></details>
        <details><summary>为什么 AI 生图里的中文经常错？</summary><p>图像模型对中文字形控制较弱。本平台在生成图之后会叠回品牌文字条；正式稿仍建议用矢量文字重新排版。</p></details>
        <details><summary>没有配置模型密钥可以用吗？</summary><p>可以。设计排版、空间合成、图片工具、矢量化和视频分镜都能在本地完成；配置密钥后会优先调用图像或对话模型。</p></details>
        <details><summary>3D 导出是什么精度？</summary><p>从画面明暗估算高度场，网格为 88×88，适合看体块和做提案示意，不替代施工图或精细建模。</p></details>
        <details><summary>案例和报价可以直接对外使用吗？</summary><p>案例为虚构提案，报价为参考区间，不含物业审批、吊装和特殊工艺。对外报价请以现场测量和材料确认后的报价单为准。</p></details>
      </div></section>
    </div>
    <div style="height:26px"></div>
  </div></div>`;
}

export function renderNotFound() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap"><div class="empty panel" style="padding:100px 20px"><div class="empty-ico">${icon("search", 24)}</div><div><b>页面走丢了</b><br/>地址可能已经更新，回首页重新选择功能。</div><div style="margin-top:14px"><a class="btn primary" href="#/">回到首页</a></div></div></div></div>`;
}
