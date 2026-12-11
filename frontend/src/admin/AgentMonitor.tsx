const AGENTS = [
  ["supervisor", "v3", "healthy", "1,240 ms", "99.98%"],
  ["admissions", "v3", "healthy", "1,380 ms", "99.95%"],
  ["academic", "v2", "healthy", "1,120 ms", "99.97%"],
  ["logistics", "v2", "degraded", "2,040 ms", "99.20%"],
  ["tool_agent", "v3", "healthy", "860 ms", "99.99%"],
];

export default function AgentMonitor() {
  return (
    <div className="admin-page">
      <section className="admin-panel">
        <div className="admin-panel-head"><h2>Agent 运行监控</h2><span>路由准确率 93.1%</span></div>
        <table>
          <thead><tr><th>Agent</th><th>版本</th><th>状态</th><th>P95</th><th>成功率</th></tr></thead>
          <tbody>{AGENTS.map((row) => <tr key={row[0]}>{row.map((cell) => <td key={cell}>{cell}</td>)}</tr>)}</tbody>
        </table>
      </section>
    </div>
  );
}