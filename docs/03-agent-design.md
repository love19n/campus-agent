# Agent 设计

## 1. Agent 角色

| Agent | 职责 | 输入 | 输出 |
|---|---|---|---|
| Supervisor | 意图识别、路由、置信度、转人工决策 | Query + 历史 | route + confidence |
| 招生 Agent | 招生政策、分数线、专业、奖助学金 | Query + 招生知识 | 回答 + 引用 |
| 教务 Agent | 选课、考试、成绩、学籍、毕业 | Query + 教务知识 | 回答 + 引用 |
| 后勤 Agent | 宿舍、食堂、校园卡、报修 | Query + 后勤知识 | 回答 + 引用 |
| 工具 Agent | 课表、校历、场馆、缴费 | Query + 工具 schema | 结构化结果 |
| 通用 Agent | 兜底、跨域问题 | Query + 全量知识 | 回答/澄清 |

## 2. 状态图

```mermaid
stateDiagram-v2
    [*] --> Preprocess
    Preprocess --> Router
    Router --> Admissions: 招生
    Router --> Academic: 教务
    Router --> Logistics: 后勤
    Router --> ToolAgent: 实时查询
    Router --> General: 兜底
    Router --> Human: 低置信/敏感
    Admissions --> Postprocess
    Academic --> Postprocess
    Logistics --> Postprocess
    ToolAgent --> Postprocess
    General --> Postprocess
    Postprocess --> [*]
```

## 3. 状态字段

| 字段 | 说明 |
|---|---|
| tenant_id / session_id | 租户与会话 |
| messages | 多轮历史 |
| rewritten_query | 指代消解后的 Query |
| route / confidence | 路由与置信度 |
| docs / citations | 召回与引用 |
| tool_calls / tool_results | 工具调用 |
| answer | 最终回答 |
| trace | 节点轨迹 |
| handoff | 转人工上下文 |

## 4. 路由策略

1. 规则/关键词优先：高频、明确意图。
2. LLM 分类兜底：长尾表达、多意图。
3. 置信度阈值：低于阈值澄清或转通用 Agent。
4. 敏感/高风险：直接转人工。
5. 多意图：拆分或交给通用 Agent。

## 5. 记忆

- 短期：最近 N 轮、槽位、上一条工具结果。
- 长期：高频问答、用户偏好、租户知识版本。
- Checkpoint：按 session/thread 持久化，支持中断恢复。
- 转人工：带完整上下文、引用、工具结果。

## 6. 错误处理

- 节点级重试：检索/模型超时 1–2 次。
- 专家失败：降级通用 Agent。
- 工具失败：熔断 + 缓存 + 提示。
- 模型失败：多模型 fallback。
- 流式中断：返回已生成部分 + 错误提示。