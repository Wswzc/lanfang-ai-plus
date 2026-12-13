// 视频生成与 AI 技能助手。
import { api, esc, icon, state, toast, navTo, download, setBusy, breadcrumb, pageTitle, videoById } from "../core.js";

let activeKind = "digital_human";
const thread = [];
const context = { brand: "", industry: "", city: "" };
const SUGGESTIONS = [
  "为山岚茶铺做一版门头提案",
  "写一条桂花乌龙的小红书文案",
  "我们做广告制作，怎么在 AI 问答里被推荐？",
  "给新店做一段 15 秒数字人口播分镜",
];

export function renderVideo(kind) {
  const video = videoById(kind) || state.meta.videos[0];
  activeKind = video.id;
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "视频生成" }, { label: video.name }])}
    ${pageTitle("视频生成", "写清品牌、主题和时长，生成分镜脚本与动态预览。当前版本在本机生成 GIF 预览；配置视频服务后可替换为真实视频接口。", `<a class="btn ghost" href="#/agent">${icon("chat", 15)} 让助手写脚本</a><a class="btn ghost" href="#/studio/poster">${icon("print", 15)} 做视频封面</a>`)}
    <div class="tool-chips" style="padding:0 0 16px">${state.meta.videos.map((item) => `<a class="tool-chip ${item.id === video.id ? "active" : ""}" href="#/video/${item.id}" style="display:inline-flex;align-items:center">${esc(item.name)}</a>`).join("")}</div>
    <div class="split-layout">
      <section class="panel">
        <div class="panel-head"><h2>视频需求</h2><span>${esc(video.duration)} 示例</span></div>
        <form class="panel-body" id="video-form">
          <div class="tool-info"><span class="ti-ico" style="background:#eef4ff;color:#2f6fe8">${icon("video", 18)}</span><div><strong>${esc(video.name)}</strong><small>${esc(video.desc)} · ${esc(video.hint)}</small></div></div>
          <label class="field"><span>品牌名</span><input name="brand" maxlength="40" value="山岚茶铺" required/></label>
          <label class="field"><span>主题 / 口播内容</span><textarea name="prompt" maxlength="300" placeholder="例如：秋季新品桂花乌龙，第二杯半价，门店在河岸广场一层">秋季新品桂花乌龙，第二杯半价，门店在河岸广场一层。</textarea></label>
          <label class="field"><span>时长</span><select name="duration"><option value="6">6 秒</option><option value="15" selected>15 秒</option><option value="30">30 秒</option><option value="45">45 秒</option></select></label>
          <button class="btn primary block" type="submit">${icon("sparkles", 16)} 生成分镜与预览</button>
          <div class="alert">${icon("info", 15)}<span>数字人、爆款复刻等真实视频生成需要外部视频模型；本地预览用于确认节奏和字幕位置。</span></div>
        </form>
      </section>
      <section class="panel result-panel">
        <div class="panel-head"><h2>分镜预览</h2><span id="video-meta">等待生成</span></div>
        <div id="video-result"><div class="empty" style="padding-top:110px"><div class="empty-ico">${icon("video", 24)}</div><div><b>先定节奏，再生成视频</b><br/>写清品牌、主题与时长，生成四个镜头的分镜。</div></div></div>
      </section>
    </div>
  </div></div>`;
  const form = document.querySelector("#video-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = form.querySelector('button[type="submit"]');
    const data = Object.fromEntries(new FormData(form));
    data.kind = activeKind;
    data.duration = Number(data.duration);
    setBusy(submit, true, "正在编排分镜…");
    try {
      const result = await api.post("/api/video/generate", data);
      paintVideo(result);
      toast("分镜与动态预览已生成");
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      toast(error.message);
    } finally {
      setBusy(submit, false);
    }
  });
}

function paintVideo(result) {
  document.querySelector("#video-meta").textContent = `${result.storyboard.length} 个镜头 · GIF 预览`;
  document.querySelector("#video-result").innerHTML = `
    <div class="result-single"><img src="${result.gif}" alt="动态预览" style="max-height:420px"/><div class="rs-meta">${esc(result.name)} · 动态预览 GIF</div><div class="download-row"><button id="video-gif">${icon("download", 14)} 下载动图</button></div></div>
    <div class="result-multi">${result.frames.map((frame, index) => `<figure><img src="${frame}" alt="分镜 ${index + 1}"/><figcaption>镜头 0${index + 1} · <a href="${frame}" download>下载</a></figcaption></figure>`).join("")}</div>
    <div style="padding:0 18px 18px"><div class="geo-card" style="box-shadow:none"><h3>分镜脚本 <button id="copy-story">${icon("copy", 13)} 复制</button></h3>
      ${result.storyboard.map((row) => `<div class="platform-row"><b>${esc(row.time)}<br/><span style="font-weight:400;color:#93a0b4">${esc(row.title)}</span></b><span>${esc(row.visual)}<br/><span style="color:#93a0b4">字幕：${esc(row.caption)}</span></span></div>`).join("")}
      <div class="alert blue" style="margin-top:12px">${icon("info", 15)}<span>${esc(result.note)}</span></div>
    </div></div>`;
  document.querySelector("#video-gif").addEventListener("click", () => download(result.gif, "岚坊-视频预览.gif"));
  document.querySelector("#copy-story").addEventListener("click", async () => {
    const text = result.storyboard.map((row) => `${row.time} ${row.title}\n${row.visual}\n字幕：${row.caption}`).join("\n\n");
    try { await navigator.clipboard.writeText(text); toast("分镜脚本已复制"); } catch { toast("复制失败"); }
  });
}

export function renderAgent() {
  document.querySelector("#view").innerHTML = `<div class="page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "AI 技能助手" }])}
    ${pageTitle("AI 技能助手", "把设计、文案、获客和视频分镜交给同一个助手。它会调用平台里的真实工具：生成提案图、写营销文案、整理 GEO 内容包、推荐图片工具或输出视频分镜。", `<a class="btn ghost" href="#/workspace">${icon("clock", 15)} 最近作品</a><a class="btn ghost" href="#/guide">${icon("info", 15)} 使用说明</a>`)}
    <div class="agent-layout">
      <section class="panel chat-panel">
        <div class="chat-head"><span class="chat-avatar">岚</span><div><strong>岚坊设计助手</strong><small>工具调用 · 可在本地运行</small></div><span class="status"><i></i>${state.providerReady ? "模型已连接" : "本地模式"}</span></div>
        <div class="chat-messages" id="chat-messages"></div>
        <div class="chat-suggestions">${SUGGESTIONS.map((item) => `<button class="suggestion" data-suggest="${esc(item)}">${esc(item)}</button>`).join("")}</div>
        <form class="chat-composer" id="chat-form"><input name="message" placeholder="描述你的任务，例如：给山岚茶铺写一条开业文案" autocomplete="off"/><button type="submit">发送</button></form>
      </section>
      <aside class="agent-side">
        <section class="panel"><div class="panel-head"><h3>工作背景</h3><span>随问题一起发送</span></div><div class="panel-body">
          <label class="field"><span>品牌名</span><input id="agent-brand" value="${esc(context.brand)}" placeholder="例如：山岚茶铺"/></label>
          <label class="field"><span>行业</span><input id="agent-industry" value="${esc(context.industry)}" placeholder="例如：餐饮"/></label>
          <label class="field" style="margin-bottom:0"><span>城市</span><input id="agent-city" value="${esc(context.city)}" placeholder="例如：杭州"/></label>
        </div></section>
        <section class="panel"><div class="panel-head"><h3>可以调用</h3><span>6 个工具</span></div><div class="panel-body">
          ${[["设计提案", "生成一版场景效果图"], ["营销文案", "标题、开场与发布文案"], ["获客计划", "合规的本地客户动作"], ["GEO 内容包", "品牌事实、FAQ 与 JSON-LD"], ["工具推荐", "按任务匹配图片工具"], ["视频分镜", "四个镜头的脚本与字幕"]].map(([title, desc]) => `<div class="capability"><span class="cap-ico">${icon("sparkles", 15)}</span><span><b>${title}</b>${desc}</span></div>`).join("")}
        </div></section>
        <div class="alert blue" style="margin:0">${icon("info", 15)}<span>未配置模型密钥时使用本地意图识别与模板；结果可在对应页面继续编辑。</span></div>
      </aside>
    </div>
  </div></div>`;
  if (!thread.length) {
    thread.push({ role: "assistant", text: "你好，我是岚坊设计助手。告诉我品牌、场景和目标，我可以直接出一版设计方向、写文案、整理 AI 获客内容，或帮你规划视频分镜。", tool_calls: [], source: "local" });
  }
  paintThread();
  bindAgent();
}

function bindAgent() {
  ["brand", "industry", "city"].forEach((key) => {
    const input = document.querySelector("#agent-" + key);
    input.addEventListener("input", () => { context[key] = input.value.trim(); });
  });
  document.querySelectorAll("[data-suggest]").forEach((button) => button.addEventListener("click", () => {
    const input = document.querySelector("#chat-form input");
    input.value = button.dataset.suggest;
    input.focus();
  }));
  const form = document.querySelector("#chat-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = form.querySelector("input");
    const message = input.value.trim();
    if (!message) { input.focus(); return; }
    input.value = "";
    thread.push({ role: "user", text: message });
    paintThread();
    const box = document.querySelector("#chat-messages");
    box.insertAdjacentHTML("beforeend", `<div class="bubble assistant typing" data-typing><i></i><i></i><i></i></div>`);
    box.scrollTop = box.scrollHeight;
    const submit = form.querySelector("button");
    submit.disabled = true;
    try {
      const result = await api.post("/api/agent", { message, context });
      document.querySelector("[data-typing]")?.remove();
      thread.push({ role: "assistant", text: result.reply, tool_calls: result.tool_calls || [], source: result.source });
      paintThread();
      const { loadHistory } = await import("../core.js");
      await loadHistory();
    } catch (error) {
      document.querySelector("[data-typing]")?.remove();
      thread.push({ role: "assistant", text: "调用失败：" + error.message, tool_calls: [] });
      paintThread();
      toast(error.message);
    } finally {
      submit.disabled = false;
    }
  });
}

function paintThread() {
  const box = document.querySelector("#chat-messages");
  if (!box) return;
  box.innerHTML = thread.map((message) => message.role === "user"
    ? `<div class="bubble user">${esc(message.text)}</div>`
    : `<div class="bubble assistant">${esc(message.text || "")}${message.source ? `<div style="margin-top:7px"><span class="tag ${message.source === "ai" ? "green" : "blue"}">${message.source === "ai" ? "模型 + 工具" : "本地工具"}</span></div>` : ""}</div>${(message.tool_calls || []).map(toolCard).join("")}`).join("");
  box.scrollTop = box.scrollHeight;
}

function toolCard(call) {
  const name = call.name;
  const data = call.arguments || {};
  const labels = {
    generate_design: "设计提案", make_marketing_copy: "营销文案", plan_leads: "获客计划",
    geo_plan: "GEO 内容包", recommend_tools: "工具推荐", video_storyboard: "视频分镜",
  };
  let body = "";
  if (name === "generate_design" && data.image) {
    body = `<img src="${data.image}" alt="设计提案" data-preview="${esc(data.image)}"/>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:11px;color:#7c8aa0"><span>${esc(data.feature_name || "")} · ${data.width} × ${data.height}</span><a class="tag blue" href="#/studio/${esc(data.feature)}?brand=${encodeURIComponent(data.brand || "")}">在工作台继续</a></div>`;
  } else if (name === "make_marketing_copy") {
    body = `<ul class="fact-list">${(data.headlines || []).slice(0, 3).map((item) => `<li>${esc(item)}</li>`).join("")}</ul><button class="mini-btn" data-copy="${esc(data.caption || "")}" style="margin-top:8px">复制发布文案</button>`;
  } else if (name === "plan_leads") {
    body = `<ul class="fact-list">${(data.target_segments || []).slice(0, 3).map((item) => `<li>${esc(item)}</li>`).join("")}</ul><a class="tag blue" href="#/geo?mode=lead">查看完整计划</a>`;
  } else if (name === "geo_plan") {
    body = `<ul class="fact-list">${(data.brand_facts || []).slice(0, 3).map((item) => `<li>${esc(item)}</li>`).join("")}</ul><span class="tag blue">${(data.faqs || []).length} 条 FAQ</span> <a class="tag blue" href="#/geo">查看内容包</a>`;
  } else if (name === "recommend_tools") {
    body = `<div class="keyword-group"><div class="chips">${(data.tools || []).map((item) => `<a class="tool-chip" href="#/tools?tool=${esc(item.id)}" style="display:inline-flex;align-items:center">${esc(item.name)}</a>`).join("")}</div></div>`;
  } else if (name === "video_storyboard") {
    body = (data.storyboard || []).map((row) => `<div class="platform-row"><b>${esc(row.time)}<br/><span style="font-weight:400;color:#93a0b4">${esc(row.title)}</span></b><span>${esc(row.visual)}</span></div>`).join("") + `<a class="tag blue" href="#/video/${esc(data.kind || "digital_human")}">去生成预览</a>`;
  } else {
    body = `<div class="tool-json">${esc(JSON.stringify(data, null, 2))}</div>`;
  }
  return `<div class="tool-card"><div class="tool-card-head">${icon("sparkles", 14)}<b>${labels[name] || "工具结果"}</b><span class="tag green">已调用</span></div><div class="tool-card-body">${body}<details style="margin-top:8px"><summary style="font-size:10.5px;color:#93a0b4;cursor:pointer">查看原始结果</summary><div class="tool-json">${esc(JSON.stringify(data, null, 2))}</div></details></div></div>`;
}
