import { useState } from "react";
import ChatWindow from "./components/ChatWindow";
import AdminApp from "./admin/AdminApp";

export default function App() {
  const [mode, setMode] = useState<"chat" | "admin">("chat");

  return (
    <div className={`app-shell ${mode === "admin" ? "app-shell-admin" : ""}`}>
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark">AI</span>
          <div>
            <h1>高校数字人客服</h1>
            <p>招生咨询 · 教务办理 · 后勤服务</p>
          </div>
        </div>
        <div className="header-actions">
          <span className="status-pill">试运行</span>
          <button className="mode-switch" onClick={() => setMode(mode === "chat" ? "admin" : "chat")}>
            {mode === "chat" ? "管理端" : "返回对话"}
          </button>
        </div>
      </header>
      <main className="app-main">
        {mode === "chat" ? <ChatWindow /> : <AdminApp />}
      </main>
      <footer className="app-footer">
        Demo：RAG + LangGraph 多 Agent + MCP 工具调用 · 回答仅供演示
      </footer>
    </div>
  );
}
