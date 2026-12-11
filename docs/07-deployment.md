# 部署与运维

## 1. 环境

- dev：本地/单机，Mock 知识库与工具。
- staging：脱敏全量知识，联调校内系统沙箱。
- prod：多租户，独立向量集合，真实工具。

## 2. K8s 拓扑

- `backend`：3–30 副本，HPA。
- `ws-gateway`：3+ 副本，Redis Pub/Sub。
- `ingest-worker`：按队列扩容。
- `eval-worker`：低优先级。
- `mysql`：主从 + 备份。
- `redis`：哨兵/集群。
- `vector-store`：FAISS / Milvus。
- `mcp-gateway`：多副本 + 策略中心。
- `ingress-nginx`：TLS、限流、灰度。

## 3. Helm

```bash
helm upgrade --install campusmind deploy/helm \
  --namespace campusmind --create-namespace \
  -f deploy/helm/values.yaml
```

## 4. 发布

1. CI：单测 + 评测门禁 + 镜像扫描。
2. CD：滚动发布，readiness/liveness。
3. 灰度：按租户/流量比例。
4. 回滚：镜像 + Prompt/知识/工具版本回滚。

## 5. 监控告警

| 指标 | 告警 |
|---|---|
| 5xx | > 1% 5 分钟 |
| 首字延迟 | > 2s |
| P95 | > 8s |
| 转人工率 | > 30% |
| 工具失败率 | > 5% |
| 队列积压 | > 1000 |

## 6. 私有化

- 离线镜像、模型权重、依赖包。
- GPU 驱动/CUDA 匹配。
- 数据不出校。
- 审计与合规。