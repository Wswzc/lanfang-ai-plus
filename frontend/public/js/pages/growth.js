// AI 智能获客：GEO 内容包、获客计划与营销文案。
import { api, esc, icon, state, toast, setBusy, breadcrumb, pageTitle, download } from "../core.js";

let mode = "geo";
let lastData = null;

const TABS = [
  { id: "geo", name: "GEO 内容包", desc: "让 AI 问答优先引用你的品牌" },
  { id: "lead", name: "获客计划", desc: "合规的本地客户开发动作" },
  { id: "copy", name: "营销文案", desc: "标题、开场与发布文案" },
];

function formFor(current) {
  if (current === "lead") {
    return `<label class="field"><span>行业</span><input name="industry" value="广告制作"/></label>
      <div class="two-fields"><label class="field"><span>城市</span><input name="city" placeholder="例如：杭州"/></label><label class="field"><span>主要渠道</span><select name="channel"><option>本地商圈</option><option>装修公司转介</option><option>小红书</option><option>抖音</option><option>老客户复购</option></select></label></div>
      <label class="field"><span>服务范围</span><textarea name="services">门头、文化墙、标识标牌和品牌物料</textarea></label>`;
  }
  if (current === "copy") {
    return `<div class="two-fields"><label class="field"><span>品牌名</span><input name="brand" value="山岚茶铺"/></label><label class="field"><span>行业</span><input name="industry" value="餐饮"/></label></div>
      <label class="field"><span>产品 / 服务</span><input name="product" value="秋季桂花乌龙与门店茶点"/></label>
      <label class="field"><span>目标人群</span><input name="audience" value="附近上班族与周末散步的年轻人"/></label>
      <div class="two-fields"><label class="field"><span>发布渠道</span><select name="channel"><option>小红书</option><option>朋友圈</option><option>抖音</option><option>公众号</option></select></label><label class="field"><span>语气</span><select name="tone"><option>专业亲切</option><option>克制简洁</option><option>活泼有梗</option></select></label></div>`;
  }
  return `<label class="field"><span>品牌名</span><input name="brand" value="山岚设计" required/></label>
    <div class="two-fields"><label class="field"><span>行业</span><input name="industry" value="广告制作"/></label><label class="field"><span>城市</span><input name="city" value="杭州"/></label></div>
    <label class="field"><span>服务范围</span><textarea name="services">门头招牌、文化墙、标识标牌与品牌视觉</textarea></label>
    <label class="field"><span>适合客户</span><input name="audience" value="附近正在筹备开业的门店与企业"/></label>`;
}

export function renderGrowth() {
  const params = new URLSearchParams(location.hash.split("?")[1] || "");
  mode = params.get("mode") || "geo";
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "AI 智能获客" }])}
    ${pageTitle("AI 智能获客", "把品牌事实、服务范围和 FAQ 整理成可被 AI 问答与搜索引用的内容，同时给出合规的本地获客动作与营销文案。", `<a class="btn ghost" href="#/studio/poster">${icon("print", 15)} 做一张海报</a><a class="btn ghost" href="#/agent">${icon("chat", 15)} 问 AI 助手</a>`)}
    <div class="geo-layout">
      <section class="panel">
        <div class="panel-head"><h2>生成设置</h2><span>不承诺排名</span></div>
        <div class="tool-chips" style="padding:0 18px 4px">${TABS.map((tab) => `<button class="tool-chip ${tab.id === mode ? "active" : ""}" data-mode="${tab.id}">${tab.name}</button>`).join("")}</div>
        <form class="panel-body" id="growth-form">
          <div class="tool-info"><span class="ti-ico" style="background:#eef4ff;color:#2f6fe8">${icon("geo", 18)}</span><div><strong id="growth-title">${esc(TABS.find((tab) => tab.id === mode)?.name)}</strong><small id="growth-desc">${esc(TABS.find((tab) => tab.id === mode)?.desc)}</small></div></div>
          <div id="growth-fields">${formFor(mode)}</div>
          <button class="btn primary block" type="submit">${icon("sparkles", 16)} 生成内容包</button>
          <div class="alert">${icon("info", 15)}<span>只使用可核实的信息；不编造资质、价格、案例、排名或客户评价。</span></div>
        </form>
      </section>
      <section class="geo-results" id="growth-results"><div class="empty panel" style="padding:80px 20px"><div class="empty-ico">${icon("chart", 24)}</div><div><b>先把品牌事实讲清楚</b><br/>填写品牌、城市和服务范围，生成结构化内容与分发计划。</div></div></section>
    </div>
  </div></div>`;
  bindGrowth();
}

function bindGrowth() {
  const form = document.querySelector("#growth-form");
  document.querySelectorAll("[data-mode]").forEach((button) => button.addEventListener("click", () => {
    mode = button.dataset.mode;
    history.replaceState(null, "", `#/geo?mode=${mode}`);
    document.querySelectorAll("[data-mode]").forEach((node) => node.classList.toggle("active", node.dataset.mode === mode));
    const tab = TABS.find((item) => item.id === mode);
    document.querySelector("#growth-title").textContent = tab.name;
    document.querySelector("#growth-desc").textContent = tab.desc;
    document.querySelector("#growth-fields").innerHTML = formFor(mode);
  }));
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = form.querySelector('button[type="submit"]');
    const data = Object.fromEntries(new FormData(form));
    setBusy(submit, true, "正在整理内容…");
    try {
      const endpoint = mode === "geo" ? "/api/growth/geo-plan" : mode === "lead" ? "/api/growth/lead-plan" : "/api/growth/copy";
      const result = await api.post(endpoint, data);
      lastData = result;
      if (mode === "geo") paintGeo(result);
      if (mode === "lead") paintLead(result);
      if (mode === "copy") paintCopy(result);
      toast("内容已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function sourceTag(result) {
  return `<span class="tag ${result.source === "ai" ? "green" : "blue"}">${result.source === "ai" ? "模型生成" : "本地模板"}</span>`;
}

function paintGeo(data) {
  const json = JSON.stringify(data.json_ld, null, 2);
  document.querySelector("#growth-results").innerHTML = `
    <article class="geo-card"><h3>品牌事实 ${sourceTag(data)}<button id="geo-copy-all">复制全部</button></h3><ul class="fact-list">${(data.brand_facts || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul></article>
    <article class="geo-card"><h3>常见问答 <span class="tag blue">${(data.faqs || []).length} 条</span></h3>${(data.faqs || []).map((faq) => `<details class="faq-item"><summary>${esc(faq.question)}</summary><p>${esc(faq.answer)}</p></details>`).join("")}</article>
    <article class="geo-card"><h3>关键词簇</h3>${Object.entries(data.keywords || {}).map(([key, values]) => `<div class="keyword-group"><strong>${key === "core" ? "核心词" : key === "long_tail" ? "长尾词" : "问题词"}</strong><div class="chips">${values.map((item) => `<span>${esc(item)}</span>`).join("")}</div></div>`).join("")}</article>
    <article class="geo-card"><h3>平台分发计划</h3><div class="platform-list">${(data.platform_plan || []).map((row) => `<div class="platform-row"><b>${esc(row.platform)}</b><span>${esc(row.action)}</span></div>`).join("")}</div></article>
    <article class="geo-card"><h3>结构化数据 JSON-LD <button id="geo-copy-json">复制代码</button></h3><div class="code-block"><button id="geo-download-json">下载 JSON</button>${esc(json)}</div></article>
    <article class="geo-card"><h3>权威信号清单</h3><ul class="check-list">${(data.authority_checklist || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul><div class="metric-row" style="margin-top:12px">${(data.metrics || []).map((item) => `<span>${esc(item)}</span>`).join("")}</div><div class="alert blue" style="margin-top:12px">${icon("info", 15)}<span>${esc(data.note || "")}</span></div></article>`;
  document.querySelector("#geo-copy-json").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(json); toast("JSON-LD 已复制"); } catch { toast("复制失败"); }
  });
  document.querySelector("#geo-copy-all").addEventListener("click", async () => {
    const text = `品牌事实\n${data.brand_facts.join("\n")}\n\nFAQ\n${data.faqs.map((faq) => `Q：${faq.question}\nA：${faq.answer}`).join("\n\n")}`;
    try { await navigator.clipboard.writeText(text); toast("内容已复制"); } catch { toast("复制失败"); }
  });
  document.querySelector("#geo-download-json").addEventListener("click", () => {
    const blob = new Blob([json], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    download(url, "岚坊-JSONLD.json");
  });
}

function paintLead(data) {
  document.querySelector("#growth-results").innerHTML = `
    <article class="geo-card"><h3>目标客户 ${sourceTag(data)}</h3><ul class="fact-list">${(data.target_segments || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul></article>
    <article class="geo-card"><h3>每周动作</h3><ul class="check-list">${(data.weekly_actions || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul></article>
    <article class="geo-card"><h3>首次沟通模板 <button id="lead-copy">复制</button></h3><div style="font-size:12px;line-height:1.8;color:#4a586e;background:#f8fbff;border:1px solid #e8effa;border-radius:9px;padding:12px">${esc(data.message_template || "")}</div></article>
    <article class="geo-card"><h3>需求确认问题</h3><ul class="fact-list">${(data.qualification_questions || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul><div class="metric-row" style="margin-top:12px">${(data.metrics || []).map((item) => `<span>${esc(item)}</span>`).join("")}</div></article>
    <article class="geo-card"><h3>合规提醒</h3><p style="margin:0;font-size:11.5px;color:#7c8aa0;line-height:1.7">${esc(data.note || "")}</p></article>`;
  document.querySelector("#lead-copy").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(data.message_template || ""); toast("沟通模板已复制"); } catch { toast("复制失败"); }
  });
}

function paintCopy(data) {
  document.querySelector("#growth-results").innerHTML = `
    <article class="geo-card"><h3>标题备选 ${sourceTag(data)}</h3><ul class="fact-list">${(data.headlines || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul></article>
    <article class="geo-card"><h3>开场句 / 钩子</h3><ul class="fact-list">${(data.hooks || []).map((item) => `<li>${esc(item)}</li>`).join("")}</ul></article>
    <article class="geo-card"><h3>发布文案 <button id="copy-caption">复制</button></h3><div style="font-size:12.5px;line-height:1.9;color:#4a586e;background:#f8fbff;border:1px solid #e8effa;border-radius:9px;padding:14px;white-space:pre-wrap">${esc(data.caption || "")}</div><div class="metric-row" style="margin-top:12px">${(data.tags || []).map((item) => `<span>#${esc(item)}</span>`).join("")}</div></article>
    <article class="geo-card"><h3>行动引导</h3><p style="margin:0 0 8px;font-size:12px;color:#4a586e;line-height:1.7">${esc(data.call_to_action || "")}</p><p style="margin:0;font-size:11.5px;color:#7c8aa0;line-height:1.7">${esc(data.audience_note || "")}</p></article>`;
  document.querySelector("#copy-caption").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(data.caption || ""); toast("文案已复制"); } catch { toast("复制失败"); }
  });
}
