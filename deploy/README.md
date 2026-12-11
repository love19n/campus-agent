# Deploy Examples

`deploy/` 下的 K8s、Helm、Nginx、Prometheus 配置是**示例模板**，用于展示生产部署形态，不是开箱即用的生产清单。

使用前请替换：

- 镜像仓库：`registry.example.com/campusmind/*`
- 域名与 TLS：`campus.example.com`、`campusmind-tls`
- 密钥：数据库密码、模型 API Key、MCP 工具鉴权
- 向量库、Redis、MySQL 的实际连接信息
- 存储类、副本数、GPU/CPU 资源配额

生产上线前还需要：网络策略、学生数据合规评估、备份恢复、灰度发布、容量压测和安全扫描。
