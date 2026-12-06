# 岚坊广告设计工作台

面向广告设计与制作团队的原创工作台，提供设计提案、平面稿空间预览、图片处理、SVG 色块矢量化、营销文案、获客计划和任务助手。界面与示范案例为独立创作，没有复制参考站点的品牌素材或文案。

## 本地启动

需要 Python 3.9 或更新版本。Windows PowerShell：

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --app-dir backend --reload
```

也可以运行 `scripts/start.ps1`。打开 <http://127.0.0.1:8000> 使用工作台；API 文档在 <http://127.0.0.1:8000/docs>。

不配置密钥时，设计提案、空间预览、图片工具、矢量化和文案模板可在本机使用。要开启图像生成或对话模型，在 `.env` 中填入兼容 OpenAI API 的地址、模型名和密钥；图像生成会产生供应商费用。密钥只从服务端环境变量读取，不会传给浏览器。

首次接入时，先从 [OpenAI API 控制台创建密钥](https://platform.openai.com/api-keys)，再把它填入项目根目录的 `.env`。可只填写 `OPENAI_API_KEY` 供图像与对话共用，也可分别填写 `IMAGE_API_KEY` 和 `LLM_API_KEY`。修改后重启服务；不要把真实密钥贴进聊天或提交到 Git。

图像提供方采用单次生成/编辑接口；助手使用函数工具调用，把获客和文案任务路由到本地业务函数。OpenAI 默认模型可在 `.env` 覆盖。接入思路参考 [图像生成指南](https://developers.openai.com/api/docs/guides/image-generation)、[函数调用指南](https://developers.openai.com/api/docs/guides/function-calling) 和 [模型目录](https://developers.openai.com/api/docs/models)。

## 已有能力

- 11 类广告场景提案：门头、文化墙、标识、活动、包装、电商图、海报、LOGO、IP、美陈和景观小品。
- 平面稿空间预览：6 个可选空间、3 种灯光和单应透视贴图。
- 19 种图片处理：抠图、背景替换、光影、尺寸、增强、修复、改色、配色分析、线稿、网点和图像识别等。
- 位图分色与 SVG 导出。
- 营销文案、合规获客计划和带工具调用的助手。
- 本地 PNG/SVG 输出与最近任务记录。

## 主要接口

- `GET /api/health`、`GET /api/meta`、`GET /api/cases`、`GET /api/history`
- `POST /api/design/generate`、`POST /api/space/compose`
- `POST /api/tools/{tool_id}`、`POST /api/vectorize`
- `POST /api/growth/copy`、`POST /api/growth/lead-plan`、`POST /api/agent`

## 注意

本项目是独立实现的原型，不属于参考网站。空间预览为示意模型；本地抠图、试穿和矢量化是传统图像算法的草稿效果。用于制作、报价或对外发布前，请确认尺寸、工艺、素材权利和文案事实。
