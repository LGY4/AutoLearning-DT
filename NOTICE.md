# NOTICE — 修改与归属声明

## 上游项目

本项目（AutoLearning / 学习资源在线生成与管理系统）基于以下开源项目修改而来：

- **DeepTutor** — <https://github.com/HKUDS/DeepTutor>
- 许可：Apache License 2.0（见 [`LICENSE`](LICENSE)）
- 上游第三方组件声明：见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)

按 Apache License 2.0 第 4(b) 条，特此说明对原始作品的修改。

## 本项目的修改（2026-12-26 起）

1. **品牌与中文化**：站点标题/描述（`web/app/layout.tsx`）、品牌图标与词标
   （`web/public/brand/*`、favicon，由 `scripts/build_brand_assets.py` 生成）、
   `web/package.json` 包名、界面与提示文案、Agent 提示词中的产品名称；
   `deeptutor/services/setup/init.py` 默认界面/回复语言改为 `zh`。
2. **学习资源中心（新增）**：
   - `deeptutor/api/routers/resource_hub.py`（注册于
     `deeptutor/modules/manifests/server.json`，路径 `/api/resource-hub`）；
   - `web/features/resources/components/ResourceHub.tsx` 与
     `web/app/(utility)/resources/page.tsx`（路径 `/resources`）；
   - `web/components/sidebar/nav-entries.ts`、`CategoryNavigation.tsx` 侧栏入口。
3. **Windows 适配修复**：`deeptutor/services/rag/pipelines/llamaindex/rerank_worker.py`
   为 stdin 强制 UTF-8，`rerank.py` 为子进程补充 `PYTHONIOENCODING=utf-8`，
   修复中文查询下本地 CrossEncoder 重排失败。
4. **本地离线嵌入/语音服务（新增）**：`scripts/local_embedding_server.py`
   （OpenAI 兼容 `/v1/embeddings`，`BAAI/bge-small-zh-v1.5`）；
   `scripts/local_stt_server.py`（OpenAI 兼容 `/v1/audio/transcriptions`，`faster-whisper`）；
   `scripts/setup_extra_providers.py`（写入 Edge TTS、本地 STT、本地 BGE 重排配置）。
5. **本地启动脚本**：`run-local.ps1` / `stop-local.ps1`
   （嵌入 8011、语音识别 8012、后端 8001、前端 3782；自动补充 ffmpeg、MiKTeX PATH）。
6. **模块与配置**：全部 25 个上游模块启用；本地配置 DeepSeek LLM/搜索、本地嵌入与重排、
   Edge TTS、本地 STT，以及可选 LightRAG / GraphRAG / rag-rerank（`requirements/autolearning.txt`）。
7. **仓库精简**：移除上游文档、素材、示例与 CI 配置等非运行内容
   （`docs/`、`assets/`、`eduhub/`、`apps/`、`packages/`、`docs-for-dev/`、
   `.github/`、`.agents/` 及贡献指南类文件）。

除上述修改外，其余代码来自上游 DeepTutor 项目，版权归其原作者所有。
