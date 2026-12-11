# MCP 与安全

## 1. MCP Gateway

```text
Agent → MCP Client → MCP Gateway
  → Tool Registry（schema/version/permission）
  → Policy Engine（租户/角色/工具 ACL）
  → Parameter Validation
  → Sandbox
  → Output Inspection
  → Audit
  → Campus System
```

- JSON-RPC 2.0。
- 工具注册：名称、版本、描述、inputSchema、权限、超时、限流。
- 网关：会话、路由、幂等、重试、熔断。
- 审计：调用方、租户、工具、参数、结果摘要、耗时。

## 2. 五层安全

| 层 | 措施 |
|---|---|
| 权限 | 租户/角色/工具 ACL |
| 参数 | JSON Schema、类型、范围、枚举、注入检测 |
| 沙箱 | 工具白名单、网络/文件限制、只读 |
| 输出 | 敏感信息脱敏、Prompt 注入检测、长度限制 |
| 审计 | 全量调用日志、可追溯 |

## 3. 工具清单

- 课表查询：学号、学期。
- 校历查询：学期、日期。
- 场馆开放：图书馆、体育馆、自习室。
- 缴费/报修/成绩：按学校接入。
- 每个工具独立权限和限流。

## 4. Prompt 注入防护

- 用户输入、知识内容、工具输出都视为数据。
- 系统 Prompt 固定边界。
- 工具调用必须经过权限和参数校验。
- 输出检查系统 Prompt 泄漏、越权建议、敏感信息。

## 5. 内容安全

- 敏感词/有害内容过滤。
- 招生政策类回答带来源和生效时间。
- 个人隐私数据脱敏。
- 高风险问题转人工。