import { useEffect, useState } from "react";
import { fetchAdminStats } from "./admin-api";
import type { AdminStats } from "./admin-api";

const CARDS: Array<[keyof AdminStats, string, string]> = [
  ["sessionsToday", "今日会话", ""],
  ["firstTokenMs", "首字延迟", "ms"],
  ["transferRate", "转人工率", "%"],
  ["selfServiceRate", "自助解决率", "%"],
  ["activeTenants", "活跃租户", ""],
];

export default function AdminDashboard() {
  const [stats, setStats] = useState<AdminStats | null>(null);

  useEffect(() => {
    void fetchAdminStats().then(setStats);
  }, []);

  return (
    <div className="admin-page">
      <section className="admin-stat-grid">
        {CARDS.map(([key, label, suffix]) => {
          const raw = stats ? stats[key] : 0;
          const value = key === "transferRate" || key === "selfServiceRate" ? (raw * 100).toFixed(1) : raw.toLocaleString();
          return (
            <div className="admin-stat" key={key}>
              <span>{label}</span>
              <strong>{value}<small>{suffix}</small></strong>
            </div>
          );
        })}
      </section>
      <section className="admin-panel">
        <div className="admin-panel-head"><h2>最近会话</h2><span>实时</span></div>
        <table>
          <thead><tr><th>会话</th><th>租户</th><th>问题</th><th>路由</th><th>状态</th></tr></thead>
          <tbody>
            {[
              ["s-9f2a", "主校区", "计算机专业分数线", "admissions", "completed"],
              ["s-8c1b", "东校区", "图书馆开放时间", "tool", "completed"],
              ["s-7d4e", "主校区", "怎么申请转专业", "academic", "completed"],
              ["s-6a9f", "东校区", "宿舍报修流程", "logistics", "handoff"],
            ].map((row) => <tr key={row[0]}>{row.map((cell) => <td key={cell}>{cell}</td>)}</tr>)}
          </tbody>
        </table>
      </section>
    </div>
  );
}