import { useState } from "react";
import AdminDashboard from "./AdminDashboard";
import KnowledgeManager from "./KnowledgeManager";
import AgentMonitor from "./AgentMonitor";
import EvaluationPanel from "./EvaluationPanel";
import "./admin.css";

const NAV = [
  { key: "dashboard", label: "运营总览" },
  { key: "knowledge", label: "知识治理" },
  { key: "agents", label: "Agent 监控" },
  { key: "evaluation", label: "评测门禁" },
];

export default function AdminApp() {
  const [tab, setTab] = useState("dashboard");
  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <div className="admin-logo">
          <span>CM</span>
          <div><strong>CampusMind</strong><small>Admin Console</small></div>
        </div>
        <nav>
          {NAV.map((item) => (
            <button key={item.key} className={tab === item.key ? "active" : ""} onClick={() => setTab(item.key)}>
              {item.label}
            </button>
          ))}
        </nav>
        <div className="admin-sidebar-footer"><span className="dot" /> 生产环境</div>
      </aside>
      <main className="admin-main">
        <header className="admin-topbar">
          <div>
            <h1>{NAV.find((item) => item.key === tab)?.label}</h1>
            <p>多租户 · 多 Agent · RAG · MCP · EvalOps</p>
          </div>
          <div className="admin-pills"><span>Demo data</span><span>租户：campus-main</span><span>角色：admin</span></div>
        </header>
        {tab === "dashboard" && <AdminDashboard />}
        {tab === "knowledge" && <KnowledgeManager />}
        {tab === "agents" && <AgentMonitor />}
        {tab === "evaluation" && <EvaluationPanel />}
      </main>
    </div>
  );
}