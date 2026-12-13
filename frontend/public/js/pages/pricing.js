// 定价与套餐：订阅 + 积分混合计费，支付为演示闭环。
import { api, applyBilling, billing, breadcrumb, esc, icon, openModal, refreshBilling, toast } from "../core.js";

const COST_LABELS = {
  design: ["设计提案", "每张"],
  freegen: ["自由生图", "每张"],
  space: ["平面转空间", "每次"],
  store: ["店铺装修", "每次"],
  model3d: ["效果图转 3D", "每次"],
  video: ["视频分镜", "每次"],
  vector: ["图片转矢量", "每次"],
  upscale: ["高清放大", "每次"],
  tool: ["图片工具", "每次"],
  copy: ["营销文案", "每次"],
  lead: ["获客计划", "每次"],
  geo: ["GEO 内容包", "每次"],
  agent: ["AI 助手", "每轮"],
};

let cycle = "month";

function planPrice(plan) {
  if (plan.custom) return null;
  if (plan.price === 0) return { amount: 0, unit: "永久免费", origin: "含 500 积分，无需绑卡" };
  if (cycle === "year") return { amount: plan.price_year, unit: "每年", origin: `约 ¥${Math.round(plan.price_year / 12)}/月，省两个月` };
  return { amount: plan.price, unit: "每月", origin: `年付 ¥${plan.price_year}` };
}

function planCard(plan) {
  const price = planPrice(plan);
  const badge = plan.highlight ? `<span class="plan-badge">最常选</span>` : plan.custom ? `<span class="plan-badge dark">按需报价</span>` : "";
  const cta = plan.custom
    ? `<button class="plan-cta ghost" data-contact>联系商务</button>`
    : plan.price === 0
      ? `<a class="plan-cta ghost" href="#/studio/culture_wall">免费开始</a>`
      : `<button class="plan-cta" data-buy="${plan.id}">选择${esc(plan.name)}</button>`;
  return `<article class="plan-card ${plan.highlight ? "featured" : ""} ${plan.custom ? "dark" : ""}">
    ${badge}
    <header><h3>${esc(plan.name)}</h3><p>${esc(plan.tagline)}</p></header>
    <div class="plan-price">${price ? `<span class="pp-amount">${price.amount === 0 ? "¥0" : "¥" + price.amount}</span><span class="pp-unit">${price.unit}</span>` : `<span class="pp-amount custom">定制</span>`}</div>
    <div class="plan-note">${price ? esc(price.origin || "不限时长，随时升级") : "按席位与调用量报价"}</div>
    <ul class="plan-features">${plan.features.map((item) => `<li>${icon("check", 14)}<span>${esc(item)}</span></li>`).join("")}</ul>
    ${cta}
  </article>`;
}

function summaryCard() {
  const account = billing.account;
  if (!account) return `<div class="billing-summary"><span>正在读取额度…</span></div>`;
  return `<div class="billing-summary">
    <div><small>当前套餐</small><strong>${esc(account.plan_name)}</strong></div>
    <div><small>剩余积分</small><strong class="acc-credits">${account.credits}</strong></div>
    <div><small>累计消耗</small><strong>${account.spent}</strong></div>
    <button class="btn ghost small" id="billing-refresh">${icon("refresh", 14)} 刷新</button>
  </div>`;
}

function packsRow() {
  return `<div class="pack-row">${(billing.packs || []).map((pack) => `<button class="pack-card" data-buy="${pack.id}">
    <span class="pk-name">${esc(pack.name)}</span>
    <span class="pk-meta"><b>${pack.credits}</b> 积分 · ¥${pack.price}</span>
    <span class="pk-cta">购买加油包 ${icon("arrow", 13)}</span>
  </button>`).join("")}</div>`;
}

function costTable() {
  const rows = Object.entries(billing.costs || {});
  return `<div class="cost-grid">${rows.map(([key, value]) => {
    const label = COST_LABELS[key] || [key, "每次"];
    return `<div class="cost-item"><span>${esc(label[0])}</span><small>${esc(label[1])}</small><b>${value} 积分</b></div>`;
  }).join("")}</div>`;
}

const COMPARE = [
  ["37 类设计场景", true, true, true, true],
  ["26 个图片工具", true, true, true, true],
  ["每月积分", "500", "1500", "6000", "按需"],
  ["真实 AI 生图", false, true, true, true],
  ["视频分镜 / 3D", "体验", true, true, true],
  ["协作席位", "1", "1", "3", "不限"],
  ["商用授权", "个人练习", "自有项目", "客户交付", "定制"],
  ["API 与私有化", false, false, false, true],
];

function compareTable() {
  const head = `<tr><th>能力</th><th>体验版</th><th class="hl">专业版</th><th>工作室版</th><th>企业定制</th></tr>`;
  const body = COMPARE.map((row) => `<tr><td>${esc(row[0])}</td>${["", "", "", ""].map((_, index) => {
    const value = row[index + 1];
    if (value === true) return `<td>${icon("check", 15)}</td>`;
    if (value === false) return `<td class="muted">—</td>`;
    return `<td>${esc(value)}</td>`;
  }).join("")}</tr>`).join("");
  return `<div class="compare-wrap"><table class="compare-table"><thead>${head}</thead><tbody>${body}</tbody></table></div>`;
}

const FAQ = [
  ["积分怎么消耗？", "本地排版渲染最低 2 积分起，接真实图像模型时按张数消耗 8 积分；设计提案按方向数计费，视频与 3D 按次计费。页面下方有完整消耗表。"],
  ["演示环境的支付会扣钱吗？", "不会。下单后点「模拟支付成功」只会在本地写入订单与积分，不产生任何真实扣款；接入微信或支付宝商户号后替换成真实支付回调即可。"],
  ["可以开票吗？", "专业版与工作室版支持开具电子普通发票，企业版支持增值税专用发票。演示环境不涉及真实开票。"],
  ["生成的方案能直接给客户吗？", "可以用于提案沟通。落地前仍要核对尺寸、材质、承重与物业审批，文字与商标需确认版权，GEO 内容不承诺搜索排名。"],
  ["团队怎么共用积分？", "工作室版 3 个席位共用同一积分池，后续可在工作台邀请成员与查看消耗明细。"],
];

export function renderPricing() {
  const view = document.querySelector("#view");
  view.innerHTML = `<div class="page pricing-page"><div class="page-wrap">
    ${breadcrumb([{ label: "首页", href: "#/" }, { label: "定价与套餐" }])}
    <section class="pricing-hero">
      <span class="hero-kicker"><i></i> 订阅 + 积分 · 按出稿量付费</span>
      <h1>一版方案的价钱，<em>换一个月不限次沟通</em></h1>
      <p>广告店、设计工作室和品牌市场部共用一套工作台：本地排版不花模型钱，需要真实出图时再消耗积分。先免费用，跑出效果再升级。</p>
      <div class="cycle-toggle">
        <button data-cycle="month" class="${cycle === "month" ? "active" : ""}">月付</button>
        <button data-cycle="year" class="${cycle === "year" ? "active" : ""}">年付 <b>省 2 个月</b></button>
      </div>
    </section>
    ${summaryCard()}
    <div class="plan-grid">${(billing.plans || []).map(planCard).join("")}</div>
    <section class="pricing-block">
      <div class="section-head"><div><div class="section-kicker">CREDIT PACKS</div><h2>积分不够时，随时加购</h2><p>加油包与套餐积分同池，永不过期，适合投标或旺季集中出稿。</p></div></div>
      ${packsRow()}
    </section>
    <section class="pricing-block">
      <div class="section-head"><div><div class="section-kicker">CREDIT COST</div><h2>积分怎么花，一目了然</h2><p>本地算法与在线模型分开计价，避免为一张草稿付出模型成本。</p></div></div>
      ${costTable()}
    </section>
    <section class="pricing-block">
      <div class="section-head"><div><div class="section-kicker">COMPARE</div><h2>四个版本差在哪</h2></div></div>
      ${compareTable()}
    </section>
    <section class="pricing-block redeem-block">
      <div><h2>有兑换码？</h2><p>运营活动与合作码可直接兑换积分，每个码每个账号限用一次。</p></div>
      <div class="redeem-form"><input id="redeem-code" placeholder="例如 LANFANG-2026" autocomplete="off"/><button class="btn primary" id="redeem-btn">兑换</button></div>
    </section>
    <section class="pricing-block faq-block">
      <div class="section-head"><div><div class="section-kicker">FAQ</div><h2>付费前常问的几件事</h2></div></div>
      ${FAQ.map(([q, a]) => `<details class="faq-item"><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join("")}
    </section>
    <section class="pricing-cta">
      <div><h2>还在用截图和拼图给客户看方案？</h2><p>先用免费额度做三版对比，觉得能省时间再付费。</p></div>
      <a class="btn primary" href="#/studio/culture_wall">免费做一版 ${icon("arrow", 15)}</a>
    </section>
  </div></div>`;
  bindPricing();
}

function bindPricing() {
  document.querySelectorAll("[data-cycle]").forEach((button) => button.addEventListener("click", () => {
    cycle = button.dataset.cycle;
    renderPricing();
  }));
  document.querySelectorAll("[data-buy]").forEach((button) => button.addEventListener("click", () => buy(button.dataset.buy)));
  document.querySelectorAll("[data-contact]").forEach((button) => button.addEventListener("click", contact));
  document.querySelector("#billing-refresh")?.addEventListener("click", async () => {
    await refreshBilling();
    renderPricing();
    toast("额度已刷新");
  });
  document.querySelector("#redeem-btn")?.addEventListener("click", async () => {
    const input = document.querySelector("#redeem-code");
    const code = (input.value || "").trim();
    if (!code) { input.focus(); return; }
    try {
      const data = await api.post("/api/billing/redeem", { code });
      applyBilling(data.billing);
      renderPricing();
      toast(`兑换成功，获得 ${data.credits} 积分`);
    } catch (error) {
      toast(error.message);
    }
  });
}

async function buy(itemId) {
  try {
    const data = await api.post("/api/billing/order", { item_id: itemId, cycle });
    const order = data.order;
    openModal(`
      <button class="modal-close" data-close aria-label="关闭">×</button>
      <h2>确认订单</h2>
      <p>${esc(order.name)} · ${order.credits} 积分</p>
      <div class="order-card">
        <div><small>订单号</small><b>${esc(order.id)}</b></div>
        <div><small>应付金额</small><b class="order-amount">¥${order.amount}</b></div>
        <div><small>到账积分</small><b>+${order.credits}</b></div>
      </div>
      <div class="pay-channels" id="pay-channels">
        ${data.channels.map((name, index) => `<button class="pay-channel ${index === 0 ? "active" : ""}" data-channel="${esc(name)}">${esc(name)}</button>`).join("")}
      </div>
      <div class="alert blue">${icon("info", 15)}<span>${esc(data.pay_hint)}</span></div>
      <div class="modal-actions"><button class="btn ghost" data-close>取消</button><button class="btn primary" id="pay-done">模拟支付成功</button></div>
    `, (modal, close) => {
      modal.querySelectorAll("[data-channel]").forEach((button) => button.addEventListener("click", () => {
        modal.querySelectorAll("[data-channel]").forEach((node) => node.classList.remove("active"));
        button.classList.add("active");
      }));
      modal.querySelector("#pay-done").addEventListener("click", async () => {
        try {
          const result = await api.post("/api/billing/pay", { order_id: order.id });
          applyBilling(result.billing);
          close();
          renderPricing();
          toast("支付成功（演示），积分已到账");
        } catch (error) {
          toast(error.message);
        }
      });
    });
  } catch (error) {
    toast(error.message);
  }
}

function contact() {
  openModal(`
    <button class="modal-close" data-close aria-label="关闭">×</button>
    <h2>企业定制与私有化</h2>
    <p>提供私有化部署、品牌风格微调、开放 API 与批量任务回调。把你的场景和预算发我们，24 小时内给方案。</p>
    <ul class="modal-list">
      <li><b>01</b><span>私有化：数据不出内网，支持内网模型网关</span></li>
      <li><b>02</b><span>API：出图、矢量化、3D 与文案接口</span></li>
      <li><b>03</b><span>培训：给设计与业务团队做一次上手课</span></li>
    </ul>
    <div class="modal-actions"><button class="btn ghost" data-close>稍后再说</button><button class="btn primary" id="contact-copy">复制商务微信</button></div>
  `, (modal) => {
    modal.querySelector("#contact-copy").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText("lanfang-ai"); toast("商务微信 lanfang-ai 已复制"); }
      catch { toast("商务微信：lanfang-ai"); }
    });
  });
}
