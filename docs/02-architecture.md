# CampusMind 架构设计

## 1. 设计目标

| 目标 | 设计手段 |
|---|---|
| 回答准确 | 路由 + RAG 混合召回 + 重排 + 引用 |
| 实时可用 | MCP 工具、缓存、降级、转人工 |
| 多租户 | 租户级知识、Agent、工具、配额、审计 |
| 可运营 | 知识治理、Badcase 回流、评测门禁 |
| 低延迟 | 流式输出、并行检索、缓存、小模型路由 |
| 可交付 | Docker、K8s、Helm、私有化、离线部署 |

## 2. 分层架构

```mermaid
flowchart LR
    subgraph Channel["渠道"]
        WEB["官网 / H5"]
        WX["微信"]
        PHONE["电话"]
    end
    subgraph Access["接入"]
        NG["Nginx"]
        API["FastAPI"]
        WS["WS/SSE"]
        VG["Voice Gateway"]
    end
    subgraph Runtime["Agent Runtime"]
        SUP["Supervisor"]
        EXPERTS["Experts"]
        TOOL["Tool Agent"]
        HANDOFF["Human Handoff"]
    end
    subgraph Knowledge["RAG Platform"]
        ING["Ingestion"]
        IDX["Index"]
        HYB["Hybrid Retrieve"]
        RR["Rerank"]
    end
    subgraph Tool["Tool Platform"]
        MCP["MCP Gateway"]
        REG["Registry"]
        SEC["Policy / Sandbox"]
    end
    subgraph Control["控制面"]
        TENANT["Tenant"]
        AGENTREG["Agent Registry"]
        EVAL["EvalOps"]
        OBS["Observability"]
    end
    Channel --> Access --> Runtime
    Runtime --> Knowledge
    Runtime --> Tool
    Control --> Runtime
```

## 3. 多租户模型

- **租户画像**：学校、校区、学院、部门；每个租户独立知识库、Agent 配置、工具权限、配额。
- **隔离级别**：逻辑隔离（tenant_id）为主，重点高校独立命名空间/独立向量集合。
- **配额**：并发会话、每日消息数、工具调用数、Token、知识库容量。
- **审计**：谁在何时问了什么、路由到哪个 Agent、调用了哪个工具、结果如何。
- **配置**：Agent Prompt、知识范围、工具白名单、转人工策略按租户覆盖。

## 4. Agent Runtime

```mermaid
flowchart TB
    P1["预处理 / Query 改写"] --> P2["Supervisor"]
    P2 -->|招生| A1["招生 Agent"]
    P2 -->|教务| A2["教务 Agent"]
    P2 -->|后勤| A3["后勤 Agent"]
    P2 -->|实时| A4["工具 Agent"]
    P2 -->|低置信/敏感| H["转人工"]
    A1 --> P3["后处理 / 引用 / 安全"]
    A2 --> P3
    A3 --> P3
    A4 --> MCP["MCP Gateway"]
    MCP --> P3
    P3 --> P4["流式输出 / 数字人"]
```

- Supervisor 只做路由，不生成最终答案。
- 专家 Agent 只关心自己的知识域和工具。
- 工具 Agent 只负责实时查询。
- 转人工带完整上下文、引用和工具结果。
- 每个节点带 `trace_id`，记录输入/输出/耗时/置信度。

## 5. RAG Platform

```mermaid
flowchart LR
    D["文档"] --> P["解析 / OCR"]
    P --> C["清洗 / 切块"]
    C --> E["Embedding"]
    E --> V[("Vector")]
    C --> B[("BM25")]
    Q["Query"] --> QR["Query 改写"]
    QR --> V
    QR --> B
    V --> F["RRF 融合"]
    B --> F
    F --> R["Reranker"]
    R --> CTX["上下文 + 引用"]
    CTX --> LLM["生成"]
```

- 结构感知切块，300–800 tokens，重叠 10%–20%。
- 元数据：来源、部门、生效时间、适用人群、版本。
- 混合召回：向量 + BM25 + 关键词/词典。
- RRF 融合，Cross-Encoder 重排，Top5 上下文。
- 回答带引用，低置信转人工。

## 6. Tool Platform

```mermaid
sequenceDiagram
    participant A as Tool Agent
    participant G as MCP Gateway
    participant R as Tool Registry
    participant S as Policy/Sandbox
    participant C as Campus System
    A->>G: tools/call
    G->>R: resolve tool + schema
    G->>S: permission + params + sandbox
    S->>C: execute
    C-->>S: result
    S-->>G: sanitized result
    G-->>A: content + audit id
```

- 工具注册：名称、版本、JSON Schema、权限、超时、限流。
- 网关：JSON-RPC、会话、路由、幂等、重试。
- 安全：权限、参数、沙箱、输出、审计五层。
- 工具：课表、校历、场馆、缴费、报修、成绩等。

## 7. 语音与数字人

- ASR：流式识别、VAD、打断、降噪。
- TTS：流式合成、音色、语速、情感。
- 数字人：口型、表情、动作状态机；WebSocket 推流。
- 交互：用户打断、回声消除、低延迟首包。
- 降级：语音不可用时回退文本对话。

## 8. 可观测性与 SLO

| 指标 | 目标 |
|---|---|
| 首字延迟 | < 1.5s |
| 端到端 P95 | < 5s |
| 路由准确率 | > 92% |
| 召回命中率 | > 87% |
| 工具成功率 | > 99% |
| 转人工率 | < 20% |
| 可用性 | 99.95% |

指标：会话数、消息数、路由分布、召回命中、重排耗时、工具调用、转人工、Token 用量。

## 9. 降级与容错

- 路由低置信：走通用 Agent 或澄清。
- RAG 无召回：转人工/官方入口。
- 工具失败：熔断 + 缓存 + 提示稍后重试。
- 模型失败：多模型 fallback。
- 语音失败：回退文本。
- 大流量：限流、排队、关闭非核心工具。

## 10. 部署拓扑

- `backend`：3–30 副本，HPA。
- `ws-gateway`：3+ 副本，Redis Pub/Sub。
- `ingest-worker`：按队列扩容。
- `eval-worker`：低优先级。
- `mysql`：主从。
- `redis`：哨兵/集群。
- `vector-store`：FAISS / Milvus。
- `mcp-gateway`：多副本 + 策略中心。
- `ingress`：TLS、限流、灰度。