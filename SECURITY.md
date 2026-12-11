# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 1.x | ✅ |

## Reporting a Vulnerability

请通过 GitHub 的 **Private vulnerability reporting** 或 Security Advisory 联系维护者，不要在公开 issue 中披露可利用细节。

报告时请尽量包含：

- 影响范围（Agent/RAG/MCP/语音/管理端）
- 复现步骤
- 是否涉及越权工具调用、学生个人信息、Prompt 注入或知识库泄漏
- 建议的修复方向

## Scope

本项目是脱敏参考实现，默认不包含真实学生数据。重点安全边界：

- MCP 五层安全（权限、参数、沙箱、输出、审计）
- 租户隔离与知识库权限
- Prompt 注入与内容安全
- 工具调用审计与限流

请勿在 issue/PR 中提交真实校内系统地址、密钥或学生个人信息。