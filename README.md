# CampusMind · 多租户高校数字人智能体平台

<p align="center">
  <img src="docs/assets/banner.svg" alt="CampusMind" width="900">
</p>

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-reference%20implementation-orange)

> Multi-Agent · RAG Platform · MCP Tool Mesh · Voice Gateway · Digital Human · EvalOps

CampusMind 是面向高校官网的多租户数字人智能体平台。学生和家长通过官网嵌入的数字人入口，用自然语言完成招生咨询、教务办理、后勤服务，以及课表、校历、场馆等实时查询。平台把知识、工具、语音、数字人形象和多 Agent 编排统一成一套可运营、可评测、可私有化交付的智能体基础设施。

> **项目说明**：本仓库是从真实项目抽象出的脱敏参考实现，重点展示**多 Agent 编排、RAG、MCP 工具治理和工程化方法**。文中的租户规模、并发、SLO、解决率等是项目背景/试运行目标，**不是本仓库的实测数据**；Demo 使用哈希 Embedding、本地知识库和样例工具，生产适配器在 `rag/`、`mcp/`、`voice/`、`deploy/` 中给出接口和示例清单。

仓库同时包含：

- **可运行 Demo 切片**：FastAPI + LangGraph + 本地知识库 + MCP JSON-RPC + React 前端。
- **生产级架构骨架**：多租户、Agent Runtime、RAG Platform、MCP Gateway、Voice Gateway、EvalOps、K8s/Helm、Prometheus 等模块与部署清单。

## 1. 平台定位

高校咨询有三个典型特征：

- 问题重复率高，招生季咨询量集中；
- 知识分散在招生、教务、后勤等多个部门；
- 非工作时间无人应答，且大量问题需要实时数据（课表、校历、场馆）。

CampusMind 用“多 Agent + RAG + 工具 + 语音/数字人”把这三类问题统一到一个入口：

- 知识类问题走 RAG，回答带引用；
- 实时类问题走 MCP 工具，结果可追溯；
- 复杂/敏感问题转人工，带上下文；
- 高频问题沉淀为知识，Badcase 回流评测。

## 2. 项目背景与设计目标

| 维度 | 设计目标 |
|---|---|
| 高校租户 | 30+，逻辑隔离，重点租户独立部署 |
| 知识规模 | 100,000+ 切片，支持增量更新 |
| 日均会话 | 50,000+ |
| 峰值并发 | 2,000+ WebSocket 连接 |
| 首字延迟 | < 1.5s |
| 端到端 P95 | < 5s |
| 可用性 | 99.95% |
| 人工转接量 | -40% |
| 高频问题自助解决率 | 82% |
| 评测集 | 200+ 高频场景 case |

> 以上是项目背景中的设计目标，不是本仓库的实测数据。本仓库只提供脱敏参考实现和合成 Demo 数据，重点在架构与核心链路。

## 3. 总体架构

```mermaid
flowchart TB
    subgraph Channel["渠道层"]
        WEB["官网嵌入 / H5"]
        WX["微信公众号 / 小程序"]
        PHONE["电话 / 呼叫中心"]
    end

    subgraph Access["接入层"]
        NG["Nginx / Ingress"]
        API["FastAPI 多副本"]
        WS["WebSocket / SSE 网关"]
        VOICE["Voice Gateway<br/>ASR / TTS"]
    end

    subgraph Agent["Agent Runtime"]
        SUP["Supervisor / 分流 Agent"]
        ADM["招生 Agent"]
        ACAD["教务 Agent"]
        LOGI["后勤 Agent"]
        TOOL["工具 Agent"]
        HANDOFF["转人工 / 工单"]
    end

    subgraph Knowledge["RAG Platform"]
        ING["Ingestion Pipeline"]
        PARSE["解析 / OCR / 清洗"]
        CHUNK["切块 / 元数据"]
        EMB["Embedding"]
        VEC[("Vector Store")]
        BM25[("BM25")]
        HYB["Hybrid Retrieve"]
        RR["Reranker"]
    end

    subgraph Tool["Tool Platform"]
        MCP["MCP Gateway"]
        REG["Tool Registry"]
        SEC["Policy / Sandbox / Audit"]
        CAMPUS["课表 / 校历 / 场馆 / 缴费"]
    end

    subgraph Control["控制面"]
        TENANT["租户 / 权限"]
        AGENTREG["Agent Registry"]
        EVAL["Evaluation / Gate"]
        OBS["Observability"]
    end

    subgraph Store["存储"]
        MYSQL[("MySQL")]
        REDIS[("Redis")]
        OBJ[("Object Storage")]
    end

    WEB --> NG
    WX --> NG
    PHONE --> VOICE --> NG
    NG --> API
    NG --> WS
    API --> SUP
    SUP --> ADM
    SUP --> ACAD
    SUP --> LOGI
    SUP --> TOOL
    SUP --> HANDOFF
    ADM --> HYB
    ACAD --> HYB
    LOGI --> HYB
    HYB --> VEC
    HYB --> BM25
    HYB --> RR
    ING --> PARSE --> CHUNK --> EMB --> VEC
    TOOL --> MCP --> REG
    MCP --> SEC
    SEC --> CAMPUS
    Control --> Agent
    Control --> Knowledge
    Agent --> Store
```

## 4. 核心能力矩阵

| 能力 | 说明 | 代码落点 |
|---|---|---|
| 多租户 | 租户级知识、Agent、工具、配额、审计 | `backend/app/security/tenant.py` |
| Supervisor 多 Agent | 分流 + 专家 Agent + 工具 Agent + 转人工 | `backend/app/agents/`、`backend/app/graph.py` |
| RAG Platform | 解析/OCR、切块、Embedding、混合召回、重排、引用 | `backend/app/rag/`、`backend/app/knowledge.py` |
| MCP Tool Mesh | 工具注册、JSON-RPC 网关、参数校验、沙箱、审计 | `backend/app/mcp/`、`backend/app/mcp_server.py` |
| 语音/数字人 | ASR/TTS、流式、打断、数字人状态 | `backend/app/voice/`、`frontend/` |
| 会话与记忆 | 多轮状态、checkpoint、短期记忆、转人工上下文 | `backend/app/session/` |
| 知识治理 | 文档生命周期、审批、版本、失效、审计 | `backend/app/knowledge/governance.py` |
| 评测 | 路由/召回/答案/工具/延迟/转人工 | `backend/app/evaluation/`、`eval/` |
| 安全 | SSO、RBAC、租户隔离、Prompt 防护、内容安全 | `backend/app/security/` |
| 可观测性 | Trace/Metrics/Log、Agent 轨迹、工具调用 | `backend/app/infrastructure/observability.py` |
| 交付 | Docker、K8s、Helm、HPA、Nginx、Prometheus | `deploy/` |

## 5. 技术栈

- **接入**：FastAPI、Uvicorn、Nginx、WebSocket、SSE
- **Agent**：LangGraph、自研 Agent Runtime、状态图、checkpoint
- **RAG**：BGE Embedding、FAISS / Milvus、BM25、RRF、BGE-Reranker
- **工具**：MCP JSON-RPC、Tool Registry、Policy Engine、Sandbox
- **语音**：ASR、TTS、流式网关、打断、数字人驱动
- **存储**：MySQL、Redis、对象存储、向量库
- **异步**：RabbitMQ / Kafka、Ingestion Worker、Eval Worker
- **前端**：React + TypeScript + Vite（对话端 + 管理端）
- **交付**：Docker、K8s、Helm、HPA、Prometheus、Grafana、OpenTelemetry

## 6. 目录结构

```text
campus-agent/
├── backend/app/
│   ├── main.py                 # API + WebSocket + MCP 入口
│   ├── graph.py                # LangGraph 父子图 / 路由 / 专家
│   ├── knowledge.py            # Demo 知识库 / BM25 / 混合召回
│   ├── mcp_server.py           # Demo MCP JSON-RPC + 五层安全
│   ├── agents/                 # Agent Runtime、Registry、Router
│   ├── rag/                    # Ingestion、Hybrid、Reranker、Query Rewrite
│   ├── mcp/                    # MCP Gateway、Tool Registry
│   ├── knowledge/              # 知识治理、版本、审批
│   ├── voice/                  # ASR/TTS/数字人网关
│   ├── session/                # 会话、记忆、checkpoint
│   ├── evaluation/             # 数据集、Runner、指标
│   ├── security/               # SSO、租户、RBAC、Prompt 防护
│   ├── infrastructure/         # Redis/MySQL/LLM Gateway/Observability
│   └── workers/                # Ingestion / Eval Worker
├── frontend/                   # 对话端 + 管理端
├── deploy/                     # K8s / Helm / Nginx / Prometheus
├── data/                       # 知识库样例
├── eval/                       # 评测集
├── scripts/                    # 入库、评测
└── docs/                       # 架构、Agent、RAG、MCP、评测、部署
```

## 7. 快速开始（Demo）

```bash
cd campus-agent
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --app-dir backend
```

```bash
curl -X POST http://127.0.0.1:8000/api/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"计算机专业的录取分数线是多少？\"}"
```

MCP：

```bash
curl -X POST http://127.0.0.1:8000/mcp ^
  -H "Content-Type: application/json" ^
  -H "X-User-Role: student" ^
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/list\",\"params\":{}}"
```

前端：

```bash
cd frontend
npm install
npm run dev
```

## 8. 生产部署

```bash
helm upgrade --install campusmind deploy/helm \
  --namespace campusmind --create-namespace \
  -f deploy/helm/values.yaml
```

核心组件：

- `backend`：FastAPI 多副本，HPA 3–30
- `ws-gateway`：WebSocket/SSE，Redis Pub/Sub
- `ingest-worker`：文档解析、OCR、切块、Embedding
- `eval-worker`：评测任务、Badcase 回流
- `mysql`：租户、知识元数据、会话、审计
- `redis`：会话、缓存、进度、锁
- `vector-store`：FAISS / Milvus
- `mcp-gateway`：工具注册、策略、沙箱
- `ingress`：TLS、限流、灰度

## 9. 文档索引

- [架构设计](docs/02-architecture.md)
- [Agent 设计](docs/03-agent-design.md)
- [RAG Pipeline](docs/04-rag-pipeline.md)
- [MCP 与安全](docs/05-mcp-security.md)
- [评测体系](docs/06-evaluation.md)
- [部署运维](docs/07-deployment.md)
- [演进路线](docs/08-roadmap.md)

## 10. 设计要点与代码落点

| 设计要点 | 代码落点 |
|---|---|
| React/TypeScript 页面与交互 | `frontend/` + `frontend/src/admin/` |
| LangGraph 父子图多 Agent | `backend/app/graph.py` + `backend/app/agents/` |
| MCP Server 与五层安全 | `backend/app/mcp/` + `backend/app/mcp_server.py` |
| FAISS + BM25 + BGE-Reranker | `backend/app/rag/` + `backend/app/knowledge.py` |
| 十万级知识库、异步入库 | `backend/app/rag/ingestion.py` + `backend/app/workers/ingest_worker.py` |
| 对话质量评测 / Badcase 归因 | `backend/app/evaluation/` + `eval/` |
| 私有化 / 资源配额 | `deploy/` + `backend/app/security/tenant.py` |

## 11. 实现状态

| 模块 | 状态 | 说明 |
|---|---|---|
| 多 Agent 路由、RAG 混合召回、MCP 工具、WebSocket、评测闭环 | ✅ 已实现（Demo） | 单机可跑，哈希 Embedding + 本地知识库 + 样例工具 |
| 管理 API、知识 API、管理端 | ✅ 已实现（Demo 数据） | 用于展示接口形态和管理端交互 |
| BGE / FAISS / Milvus / Redis / MySQL / LLM Gateway | 🔌 适配器接口 | 生产替换点，见 `rag/`、`infrastructure/` |
| 多租户、知识治理、RBAC、配额、审计 | 🟡 基础实现 | 策略/接口/表结构已给出，完整隔离需接真实存储 |
| 语音、数字人驱动、EvalOps | 🟡 部分/路线图 | 网关与指标接口已给出，按硬件/业务接入 |
| K8s / Helm / Jenkins / Prometheus | 📦 示例模板 | 替换镜像、域名、密钥后使用 |

## 12. 路线图

- **V1（当前）**：多 Agent 路由、RAG 混合召回、MCP 工具、WebSocket、评测闭环。
- **V2**：多租户、知识治理、语音/数字人、管理端、EvalOps。
- **V3**：Agent 长期记忆、主动服务、跨校区知识联邦、成本优化。

> 说明：Demo 为了单机可跑，使用哈希 Embedding、本地知识库和样例工具；生产架构通过 `rag/`、`mcp/`、`deploy/` 中的接口与清单替换为 BGE、FAISS/Milvus、校内系统和 K8s。

## 13. Contributing & License

- 贡献指南：[CONTRIBUTING.md](CONTRIBUTING.md)
- 安全策略：[SECURITY.md](SECURITY.md)
- 实现状态：[docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md)
- License：[MIT](LICENSE)