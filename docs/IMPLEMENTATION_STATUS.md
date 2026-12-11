# Implementation Status

本仓库是脱敏参考实现，不是完整生产系统。下面明确区分“已实现”“适配器接口”“路线图”。

## ✅ 已实现（Demo 可跑）

| 模块 | 文件 | 说明 |
|---|---|---|
| FastAPI + WebSocket | `backend/app/main.py` | 对话、MCP、管理/知识 API |
| LangGraph 多 Agent | `backend/app/graph.py` | 路由 + 专家子图 + 工具 Agent |
| 本地知识库/RAG | `backend/app/knowledge.py` | 切块、哈希向量、BM25、RRF、规则重排 |
| MCP JSON-RPC | `backend/app/mcp_server.py` | tools/list、tools/call、五层安全 |
| 转人工/引用 | `backend/app/graph.py` | 低置信/无召回兜底 |
| 管理端 | `frontend/src/admin/` | Demo 数据，可接真实 API |
| 评测样例 | `eval/`、`backend/app/evaluation/` | 路由/召回/答案指标 |

## 🔌 适配器接口（生产替换）

- `backend/app/rag/`：解析/OCR、Ingestion、BGE Embedding、FAISS/Milvus、Reranker、Query 改写。
- `backend/app/mcp/`：MCP Gateway、Tool Registry、策略/沙箱。
- `backend/app/voice/`：ASR/TTS/数字人驱动。
- `backend/app/infrastructure/`：Redis、MySQL、LLM Gateway、Observability。
- `backend/app/workers/`：Ingestion/Eval Worker。

## 🟡 部分实现 / 路线图

- 完整多租户隔离、知识治理审批流、语音打断/回声消除、长期记忆。
- 生产级 EvalOps、灰度发布、跨校区知识联邦。

## 📦 示例模板

- `deploy/k8s/`、`deploy/helm/`、`deploy/nginx/`、`deploy/observability/`、`Jenkinsfile`。
- 替换镜像、域名、密钥、存储类后使用。

## 数据说明

- 所有知识文档、课表、校历、场馆、评测样本均为合成数据。
- 不包含真实学生信息、校内系统地址或密钥。