# 岚坊 AI+ · 广告设计 AI 工具平台

面向广告设计与制作场景的 AI 工作台：从门头、文化墙、景观小品，到海报、菜单、包装、电商图与视频分镜，把一句 brief 变成可以继续修改的方案。前后端均可本地运行，不配置模型密钥也能完成排版、图片处理和空间预览。

> 本项目是独立实现，界面结构与行业功能分类参考了同类广告设计平台，但品牌名、文案、案例、示例图和代码均为原创或程序生成，没有复制参考站点的素材与文案。生成结果为方案草稿，制作前请核对尺寸、材质、版权与文案事实。

## 功能全景

### 门户首页

- 蓝紫渐变 Hero、自然语言创作框、参考图、比例选择与热门功能标签。
- 8 张主功能卡（3 大 + 5 小），带按需生成的功能预览图。
- 8 个分类、37 类广告设计场景：文化建设、图文广告、品牌视觉、活动展陈、标识标牌、活动物料、包装、电商与新媒体。
- 视频生成区、26 个 AI 图片工具的 8 大分组、最近使用、新手教程与客服 / 教程悬浮面板。
- 数据信任条与定价转化条，把「本地渲染不花模型成本、专业版 ¥99/月」讲清楚。
- 全局搜索、响应式导航、登录说明弹窗、图片灯箱与本地作品工作台。
- **定价页**：月付 / 年付切换、四档套餐、积分加油包、积分消耗表、版本对比、兑换码、FAQ 与演示支付弹窗；顶部常驻当前积分。

### 设计工作台（37 类场景）

文化建设：文化墙、浮雕墙、景观小品、门头招牌。

图文广告：海报、名片、折页、单页、画册、台历、工牌 / 胸卡、不干胶、菜单、车贴、电梯广告、高炮、喷绘、写真、灯箱、展板、易拉宝 / 展架。

品牌视觉：LOGO、VI、IP 形象。活动展陈：美陈、活动美陈、会议美陈、婚礼美陈、展台。另有标识标牌、活动物料、包装、电商主图、Banner、直播背景、朋友圈海报、旅游邀约海报。

工作台支持品牌、行业、风格、材质、氛围、副标题和补充说明；一次生成 1-4 个方向；可切换比例；可下载 PNG；文化墙等场景附带按面积、工艺、复杂度估算的参考报价区间。

### 独立功能页

- **自由创作生图**：文本生图，支持参考图、风格、比例与多张输出。配置图像模型时调用模型，否则生成本地抽象构图 + 字体排版。
- **图片转矢量 / 分层**：主色量化、轮廓提取、SVG 输出，按色层拆分并逐层下载；另有线稿描摹模式。
- **图片转高清**：2× / 4× 放大、边缘保留与锐化；可接外部超分服务；提供前后对比滑杆。
- **AI 实用工具**：26 种能力，包含抠图、换背景、去阴影、加阴影、重新打光、尺寸调整、增强、修复、摆正、精修、改色、配色分析、线稿、实景转平面、结构特效、扩图、消除、多尺寸导出、拼图、老照片上色、图像识别等。
- **平面转空间**：把设计稿按单应透视贴进大堂、走廊、展厅、店面等空间，支持不同光线。
- **店铺一键装修**：可选上传户型图，按奶茶、咖啡、服装、便利店、餐饮、药妆生成带招牌、吧台、货架、灯光与座位的装修示意。
- **效果图转 3D**：从画面明暗估算高度场，生成 3D 预览，并导出 OBJ + MTL + 贴图，可导入 Blender / C4D / 3ds Max。
- **视频生成**：数字人、爆款复刻、首尾帧动画、直播切片；生成四镜头分镜、字幕、关键帧和 GIF 动态预览。
- **AI 智能获客**：GEO 内容包（品牌事实、FAQ、关键词簇、平台分发计划、JSON-LD、权威信号清单）、合规获客计划、营销文案。
- **AI 技能助手**：多轮工具调用，可调用设计生成、营销文案、获客计划、GEO、工具推荐与视频分镜，并把图片结果直接回显在对话里。
- **案例库 / 工作台 / 教程**：12 个虚构案例、最近作品、使用说明与 FAQ。

## 技术架构

```
frontend/
  index.html          门户骨架、导航、客服悬浮面板、SEO 元信息
  public/app.css      设计系统与响应式布局
  public/js/          原生 ES Modules：core / 路由 / 首页 / 工作台 / 工具 / 空间 / 视频 / 获客 / 助手
backend/app/
  main.py             FastAPI 路由、上传校验、输出与历史
  catalog.py          8 分类、37 场景、示例 brief、首页入口卡
  render_design.py    基础提案渲染器（文化墙、门头、LOGO、IP、包装等）
  render_ext.py       扩展渲染器（印刷、VI、美陈、展台、电商、视频等）
  showcase.py         按需生成门户 / 分类预览图并缓存
  image_ops.py        19+ 图片算法
  vectorize.py        色块分层 / 线稿 SVG
  upscale.py          本地超分 + 可选远程服务
  freegen.py          文本生图（远程模型 / 本地抽象构图）
  store.py            店铺装修示意
  model3d.py          高度场预览与 OBJ 导出
  video.py            分镜、关键帧与 GIF
  growth.py           文案、获客计划、GEO 内容包
  agent.py            多轮工具调用与本地意图回退
  providers.py        OpenAI 兼容图像 / 对话适配器
  storage.py          outputs、最近任务、上传校验
```

**技术选型与实现要点**

- FastAPI + Uvicorn 提供 API 与静态托管，Pydantic 做输入约束。
- Pillow 负责字体排版、渐变、阴影、透视与 GIF；OpenCV / NumPy 负责量化、轮廓、Canny、inpaint、放大与调色。
- 设计提案全部由程序绘制：版式、配色、工艺说明与品牌文字都可复现，不依赖随机网络图片。
- 预览图按需生成并落盘到 `backend/data/showcase/`，第二次访问直接命中缓存。
- AI 侧采用 OpenAI 兼容的 `/images/generations`、`/images/edits`、`/chat/completions`；对话工具调用为多轮循环，最多 4 轮、每轮最多 3 个工具，异常时自动回退到本地规则。
- 所有外部调用失败都会回退到本地能力，页面不会因缺少密钥而不可用。

## 本地启动

需要 Python 3.9+（已在 3.9 与 Pillow 10.4 环境验证）。Windows PowerShell：

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --app-dir backend --reload
```

或直接运行：

```powershell
.\scripts\start.ps1
```

打开 <http://127.0.0.1:8000>，API 文档在 <http://127.0.0.1:8000/docs>。默认端口 8000。

## 配置模型（可选）

复制 `.env.example` 为 `.env`，填入任意 OpenAI 兼容服务：

```ini
IMAGE_API_BASE=https://api.openai.com/v1
IMAGE_API_KEY=sk-...
IMAGE_MODEL=gpt-image-1

LLM_API_BASE=https://api.openai.com/v1
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
```

- 图像接口需支持 `/images/generations` 与 `/images/edits`。
- 对话接口需支持 `/chat/completions` 与 `tools` 函数调用。
- 国内服务可使用各自兼容地址与模型 ID（如火山方舟、硅基流动、阿里云百炼兼容模式），以服务商文档为准。
- 超分服务可选：`UPSCALE_API_BASE` + `UPSCALE_API_KEY`，约定 `POST {BASE}/upscale` 返回 `image` / `b64_json` / `url`。
- 密钥只从服务端环境变量读取，不会出现在前端代码或页面里。

## 商业化与计费

平台按「订阅 + 积分」混合计费，面向图文广告制作店、设计工作室与品牌市场部：

| 版本 | 价格 | 每月积分 | 定位 |
| --- | --- | --- | --- |
| 体验版 | ¥0 | 500（一次性） | 先跑通一版可交差的方案 |
| 专业版 | ¥99/月，¥999/年 | 1500 | 广告店日常出稿，一个客户即回本 |
| 工作室版 | ¥299/月，¥2999/年 | 6000 | 3 席位共用积分池，批量交付 |
| 企业定制 | 按需报价 | — | 私有化部署、品牌微调与开放 API |

- 积分消耗写在 `backend/app/billing.py` 的 `COSTS`：本地渲染最低 2 积分，真实生图 8 积分/张，视频与 3D 按次计费；前端定价页直接读取这张表，不会出现前后不一致。
- 账户按浏览器端 `X-Client-Id` 区分，数据落在 `backend/data/accounts.json` 与 `orders.json`；两者已被 `.gitignore` 排除。
- 支付为**演示闭环**：`POST /api/billing/order` 下单 → 前端「模拟支付成功」调用 `POST /api/billing/pay` 标记已支付并发放积分，不产生真实扣款。
- 接真实支付时，只需在微信/支付宝的回调里调用 `billing.pay_order(order_id)`，业务逻辑无需改动。
- 兑换码在 `billing.REDEEM_CODES` 维护，演示码：`LANFANG-2026`（500 积分）、`ADPRO-1000`（1000 积分），每个账号限用一次。
- 积分不足时接口返回 `402` 与结构化 `detail`，前端自动弹出升级弹窗并跳到定价页。

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 运行状态与模型配置 |
| GET | `/api/meta` | 分类、37 场景、工具、视频、比例、教程 |
| GET | `/api/cases` | 12 个虚构案例 |
| GET | `/api/showcase/{id}.png` | 功能预览图（缓存） |
| POST | `/api/design/generate` | 场景提案，1-4 个方向 |
| POST | `/api/design/quote` | 材质参考报价区间 |
| POST | `/api/freegen` | 文本生图（可带参考图） |
| POST | `/api/vectorize` | SVG 色块 / 分层 / 线稿 |
| POST | `/api/upscale` | 2× / 4× 放大 |
| POST | `/api/tools/{tool_id}` | 26 种图片处理 |
| POST | `/api/space/compose` | 平面稿空间合成 |
| POST | `/api/store/render` | 店铺装修示意 |
| POST | `/api/model3d` | 3D 预览 + OBJ / MTL / 贴图 |
| POST | `/api/video/generate` | 分镜 + 关键帧 + GIF |
| POST | `/api/growth/copy` | 营销文案 |
| POST | `/api/growth/lead-plan` | 合规获客计划 |
| POST | `/api/growth/geo-plan` | GEO 内容包 |
| POST | `/api/agent` | 多轮工具调用助手 |
| GET | `/api/history` | 最近任务 |
| GET | `/api/billing` | 套餐、积分包、账户余额与消耗规则 |
| POST | `/api/billing/order` | 创建套餐 / 积分包订单（演示） |
| POST | `/api/billing/pay` | 标记订单已支付并发放积分（演示） |
| POST | `/api/billing/redeem` | 兑换码兑换积分 |
| GET | `/api/billing/orders` | 当前账号订单列表 |
| GET | `/api/download/{file}` | 下载输出文件 |

## 测试

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

覆盖：门户与元数据、场景提案与下载、工具与 SVG 分层、高清放大、空间合成、店铺装修、3D 导出、自由生图、视频分镜、GEO、工具调用助手、订阅积分与 402 额度保护。全部测试使用本地回退，不需要密钥。

## 目录与产物

- 生成结果：`backend/data/outputs/`（已被 Git 忽略）。
- 历史记录：`backend/data/history.jsonl`（已被 Git 忽略）。
- 预览缓存：`backend/data/showcase/`（已被 Git 忽略，可安全删除后重新生成）。

## 已知边界

- 本地排版不等于真实摄影效果；人物、材质与光线需要图像模型或专业渲染。
- 图像模型对中文字形控制较弱，系统会在 AI 图上重新叠加品牌文字条；正式稿请用矢量文字重排。
- 3D 为高度场示意（88×88 网格），用于体块沟通，不替代建模与施工图。
- 报价为参考区间，不含物业审批、吊装、夜间施工与特殊工艺。
- 矢量化、抠图、老照片上色等传统算法适合草稿；印刷前请检查路径、最小线宽与色彩模式。
- GEO 内容不承诺任何平台排名，只帮助品牌信息被检索与引用。

## License / 使用说明

本仓库用于学习、演示与二次开发。参考站点的商标、图片、文案与素材不包含在本项目中；请勿将本项目生成的虚构案例冒充真实客户案例对外宣传。
