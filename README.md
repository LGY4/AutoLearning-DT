# AutoLearning · 学习资源在线生成与管理系统

本科毕业设计《学习资源在线生成与管理系统的设计与实现》的项目实现（作者：李国阳 / LGY4，学号 2312402060437）。

本项目以开源项目 [DeepTutor](https://github.com/HKUDS/DeepTutor)（Apache-2.0）为底座进行二次开发：
沿用其智能体运行时、统一会话协议、知识库 RAG 与前后端框架，在基础上完成品牌化、默认中文化、
“学习资源中心”等增量功能，并启用全部功能模块。修改与归属声明见 [`NOTICE.md`](NOTICE.md)；
许可证见 [`LICENSE`](LICENSE) 与 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

---

## 1. 系统能力（均为真实实现，非演示数据）

### 1.1 学习资源生成

| 能力 | 说明 | 入口 |
| --- | --- | --- |
| AI 对话讲解 | 多轮对话、概念讲解、多智能体协作（Agent Loop + 工具调用） | `/chat` |
| 解题（deep_solve） | 分步推理求解，附可核验过程 | `/solver`、对话能力 `deep_solve` |
| 出题（deep_question） | 生成选择/填空/简答等题目并自动入库 | `/question`、能力 `deep_question` |
| 深度研究（deep_research） | 联网搜索（DeepSeek 搜索）+ 多轮检索 + 报告生成 | `/research` |
| 可视化（visualize） | 图表/思维导图/Mermaid 等生成与渲染 | 对话能力 `visualize` |
| 数学动画（math_animator） | Manim 动画脚本生成 + LaTeX 渲染（ffmpeg + MiKTeX） | 对话能力 `math_animator` / `animate` |
| 教材生成（Book） | 先定目录骨架，再逐页生成学习教材（可导出） | `/learning/books` |
| 阅读材料 | 文档/网页/视频素材导入、阅读与问答 | `/learning/reading` |
| 视频课（video-lesson） | 脚本 → 配音（edge-tts）→ 合成视频 | 对话能力 `video_lesson` |
| 协作写作（Co-Writer） | Markdown/块编辑、AI 改写、闪卡导出 | `/co-writer` |
| 个性化学习（Mastery Path） | 学习路径与掌握度评估 | `/learning/mastery` |
| 演示文稿 | 内置 pptx 技能由智能体生成并导出 | 对话技能 `pptx` |

### 1.2 学习资源管理

| 能力 | 说明 | 入口 |
| --- | --- | --- |
| **学习资源中心** | **本课题新增**：聚合教材、阅读材料、写作文档、题库、收藏夹、知识库六类真实资源，支持按类型筛选、关键字搜索、时间排序与直达管理页 | `/resources` |
| 知识库 | 上传文档 → 解析（PyMuPDF/pymupdf4llm/Docling/LiteParse/MarkItDown）→ 本地 BGE 向量 + BM25 混合检索（LlamaIndex + FAISS）+ 本地 BGE 重排；支持 GitHub/网页/文件夹来源与版本化索引 | `/knowledge-bases` |
| 题库 | 对话/出题产生的题目自动入题本，支持分类、错题、掌握度与练习 | `/space/questions` |
| 收藏夹 | 保存对话、研究、写作等输出并归档 | `/notebooks` |
| 任务板 / 日历 | 学习任务看板、日程与 iCal 导出 | `/kanban`、`/calendar` |
| 学习记忆 / 日志 | L1–L3 分层学习记忆与学习日志 | `/memory`、`/space/journal` |
| 伙伴 / 渠道接入 | Partners 与 IM 渠道机器人（Telegram/Slack/飞书/钉钉/企微/QQ/Zulip 等） | `/partners` |
| 设置与就绪 | 模型、嵌入、搜索、语音、模块等配置与就绪检查 | `/settings` |
| 外部知识源连接器 | Obsidian 笔记库（本机已接入“本地学习笔记库”并实测问答引用）、本地文件夹索引（connect-folder）、IMA、Kiwix；MarginNote 仅 macOS/iPad | 知识库页面 / API |

## 2. 本课题的二次开发内容

1. **品牌与中文化**：站点标题/描述、界面词标（`AutoLearning` logo/wordmark/favicon）、
   默认界面语言 `zh`、系统提示词中的产品名称，以及中英文词条中的品牌替换。
2. **学习资源中心（新增功能）**：
   - 后端 `deeptutor/api/routers/resource_hub.py`，路由 `/api/resource-hub/items`，
     复用各模块真实读取函数（`book.list_books`、`reading.list_library_materials`、
     `co_writer.list_documents`、`notebook.list_notebooks`、`question_notebook.list_entries`、
     `knowledge.list_knowledge_bases`）做只读聚合，单源失败不影响整体。
   - 前端 `web/features/resources/components/ResourceHub.tsx` 与页面 `/resources`，
     侧栏“工作台”分区新增“学习资源中心”入口。
3. **本地离线嵌入服务**：`scripts/local_embedding_server.py` 用本地
   `BAAI/bge-small-zh-v1.5`（512 维）提供 OpenAI 兼容 `/v1/embeddings`，
   使知识库/RAG 无需外部嵌入 API 即可完全离线运行。
4. **本地语音识别服务**：`scripts/local_stt_server.py` 用本地 `faster-whisper` 模型
   提供 OpenAI 兼容 `/v1/audio/transcriptions`（8012 端口，免 Key）。
5. **Windows 适配修复**：LlamaIndex 重排子进程（`rerank_worker.py`）在 Windows 下默认用
   ANSI 代码页读取 stdin，导致中文候选文本解码错乱、CrossEncoder 报
   `TextInputSequence must be str`；已为子进程强制 UTF-8，本地 BGE 重排正常生效。
6. **全功能模块启用**：25 个模块全部启用并就绪——
   `providers`、`partners`、`parser-docling` / `parser-liteparse` / `parser-markitdown` /
   `parser-pymupdf4llm`、`renderer-manim`，以及 LightRAG / GraphRAG / rag-rerank 可选 RAG 扩展。
7. **本地化运行配置**：
   - LLM：DeepSeek `deepseek-chat`（`https://api.deepseek.com/v1`），密钥通过环境变量 `DT_DEEPSEEK_KEY` 注入；
   - 嵌入：本地 BGE（`http://127.0.0.1:8011/v1/embeddings`，512 维）；
   - 搜索：`deepseek`（`/v1/tools/search`，与 LLM 同 Key）；
   - 重排：本地 `BAAI/bge-reranker-base`（LlamaIndex `reranker_model`）；
   - 语音合成 TTS：`edge`（`zh-CN-XiaoxiaoNeural`）；
   - 语音识别 STT：本地 faster-whisper（8012，模型 `data/models/faster-whisper-small` 或 `base`）；
   - 外部知识源：Obsidian 连接器把本地 Markdown 笔记目录注册为知识库（`connect-obsidian`）；
   - 网页抓取：默认 `local`（进程内 httpx + readability）；
   - 模型下载走 `HF_ENDPOINT=https://hf-mirror.com`；默认端口 8001 / 3782；
   - 一键启动脚本 `run-local.ps1`（自动加入 ffmpeg 与 MiKTeX 的 PATH）。

## 3. 功能差异与运行前提

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| 全部 25 个 Python 模块 | 启用且就绪 | 额外包含 `parser-docling`/`parser-liteparse`/`parser-markitdown`/`renderer-manim`/`providers`/`partners` |
| ffmpeg | 需要 | 视频课、math_animator 依赖；`run-local.ps1` 会自动加入 `C:\ffmpeg\bin` |
| LaTeX（MiKTeX） | 需要 | math_animator 依赖 `latex`/`dvisvgm`；`winget install MiKTeX.MiKTeX`，`run-local.ps1` 自动加入 PATH |
| GraphRAG / LightRAG / rag-rerank | 已安装 | `graphrag`、`lightrag-hku`、`sentence-transformers<6`；知识库可选 `graphrag`、`lightrag` 管线 |
| 联网搜索 / 抓取 | 已配置 | 搜索 = DeepSeek；抓取 = local |
| TTS / STT | 已配置 | TTS = edge；STT = 本地 faster-whisper（8012） |
| 系统 PATH | 已持久化 | 用户级 PATH 已加入 `C:\ffmpeg\bin` 与 MiKTeX 的 `bin\x64` |
| 图像/视频生成 provider | 未配置 | 需外部付费 Key（火山方舟 Seedream/Seedance、OpenAI、DashScope、SiliconFlow 等），在设置→模型里添加即可启用 |
| Obsidian / MarginNote / IMA / Kiwix 连接器 | 按需 | 在知识库页面连接对应本地软件/账号即可 |

## 4. 快速开始（Windows 11，Python 3.11 + Node.js 22/24）

```powershell
# 0) 系统工具（如未安装）
winget install --id MiKTeX.MiKTeX -e      # LaTeX（math_animator）
# ffmpeg 可放 C:\ffmpeg\bin（run-local.ps1 会自动加入 PATH）

# 1) 创建 Python 环境并安装依赖
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements/autolearning.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
# 可选 RAG 扩展（GraphRAG / LightRAG / 本地重排）与本地语音识别
.\.venv\Scripts\python.exe -m pip install "lightrag-hku==1.5.7" "graphrag>=3.0.1,<4.0.0" "sentence-transformers>=3.0.0,<6.0.0"
.\.venv\Scripts\python.exe -m pip install "faster-whisper>=1.1.0"
# 离线模型：本地嵌入 BGE、重排 BGE（已缓存）；语音识别模型放于 data/models/faster-whisper-small（优先）
# 或 data/models/faster-whisper-base（兜底）。下载示例：
#   $env:HF_ENDPOINT="https://hf-mirror.com"
#   python -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-small')"
# 并把 config.json / tokenizer.json / vocabulary.txt / model.bin 复制到 data/models/faster-whisper-small

# 2) 安装前端依赖
cd web
npm ci --legacy-peer-deps
cd ..

# 3) 初始化运行时目录（数据写入 data/，已 .gitignore）
$env:DEEPTUTOR_HOME = (Get-Location).Path
.\.venv\Scripts\python.exe -m deeptutor_cli.main init --non-interactive

# 4) 配置模型/嵌入/搜索/端口：编辑 setup.local.json 后执行（Key 通过环境变量传入，不写进 JSON）
$env:DT_DEEPSEEK_KEY = "<你的 DeepSeek API Key>"
.\.venv\Scripts\python.exe -m deeptutor_cli.main config apply setup.local.json

# 5) 语音 TTS/STT 与本地重排（写入 data/user/settings/model_catalog.json 与 llamaindex.json）
.\.venv\Scripts\python.exe scripts\setup_extra_providers.py

# 6) 一键启动：本地嵌入(8011) + 本地语音识别(8012) + 后端(8001) + 前端(3782)
.\run-local.ps1
```

浏览器打开 <http://127.0.0.1:3782>。

`setup.local.json` 的关键内容：

```json
{
  "llm": { "provider": "deepseek", "model": "deepseek-chat", "base_url": "https://api.deepseek.com/v1", "api_key_env": "DT_DEEPSEEK_KEY" },
  "embedding": { "provider": "custom", "model": "BAAI/bge-small-zh-v1.5", "base_url": "http://127.0.0.1:8011/v1/embeddings", "dimension": 512 },
  "search": { "provider": "deepseek", "api_key_env": "DT_DEEPSEEK_KEY" },
  "system": { "backend_port": 8001, "frontend_port": 3782 }
}
```

## 5. 目录结构（与本课题改动相关的部分）

```
AutoLearning/
├─ deeptutor/                        # 后端（FastAPI，按模块组织）
│  ├─ api/routers/resource_hub.py    # 本课题新增：学习资源中心聚合接口
│  ├─ modules/manifests/server.json  # 路由注册（含 resource-hub）
│  ├─ services/setup/init.py         # 默认中文界面设置
│  ├─ services/rag/pipelines/llamaindex/rerank_worker.py  # Windows UTF-8 修复
│  └─ ...（agents / knowledge / book / co_writer / reading / runtime / services ...）
├─ deeptutor_cli/                    # CLI（init / config / module / serve / start ...）
├─ web/                              # 前端（Next.js 16 + React 19 + Tailwind）
│  ├─ app/(utility)/resources/       # 本课题新增：/resources 页面
│  ├─ features/resources/            # 资源中心组件
│  ├─ components/sidebar/            # 侧栏入口（nav-entries.ts / CategoryNavigation.tsx）
│  ├─ locales/{zh,en}/app.json       # 词条（默认 zh）
│  └─ public/brand/                  # AutoLearning 品牌图（scripts/build_brand_assets.py 生成）
├─ scripts/
│  ├─ local_embedding_server.py      # 本地 BGE 嵌入服务（8011）
│  ├─ local_stt_server.py            # 本地 faster-whisper 语音识别服务（8012）
│  ├─ setup_extra_providers.py       # 写入 TTS/STT/重排 profile
│  └─ build_brand_assets.py          # 品牌图生成
├─ requirements/autolearning.txt     # 全功能模块依赖集合
├─ run-local.ps1 / stop-local.ps1    # 本地一键启动/停止
├─ setup.local.json                  # 本地模型/搜索/端口配置（不入库）
├─ data/                             # 运行时数据（不入库；含模型与一次性配置脚本）
├─ NOTICE.md                         # 二次开发与归属声明
├─ LICENSE / THIRD_PARTY_NOTICES.md  # Apache-2.0 许可与第三方声明
└─ tests/                            # 自动化测试
```

## 6. 许可

本项目基于 DeepTutor（Copyright HKUDS / DeepTutor contributors）修改，按
[Apache License 2.0](LICENSE) 发布。上游版权、许可与第三方声明见 `LICENSE`、
`THIRD_PARTY_NOTICES.md` 与 `NOTICE.md`。
