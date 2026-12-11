# Contributing

感谢你对 CampusMind 的关注。这个仓库是脱敏参考实现，欢迎提交 issue、文档改进和可复现的 PR。

## 开发环境

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
```

前端：

```bash
cd frontend
npm install
npm run dev
```

## 提交前检查

- [ ] `python -m compileall -q backend/app` 通过
- [ ] `pytest -q` 通过
- [ ] 前端 `npm run build` 通过
- [ ] 不提交密钥、学生个人信息、校内系统真实地址
- [ ] PR 描述写清楚：背景、改动、验证方式

## 代码风格

- Python 3.10+，类型注解优先。
- Agent/RAG/MCP 各自独立目录；生产适配器不要直接耦合 Demo 数据。
- 新增工具必须声明 inputSchema、权限和超时。