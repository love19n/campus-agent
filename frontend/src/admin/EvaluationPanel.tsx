const RUNS = [
  ["qa_200", "v4", "93.1%", "88.4%", "86.9%", "passed"],
  ["qa_200", "v3", "91.8%", "87.1%", "85.2%", "passed"],
  ["qa_multiturn_80", "v2", "—", "84.6%", "82.0%", "passed"],
];

export default function EvaluationPanel() {
  return (
    <div className="admin-page">
      <section className="admin-panel">
        <div className="admin-panel-head"><h2>评测与门禁</h2><span>路由 ≥ 92% · 召回 ≥ 87% · 答案 ≥ 85%</span></div>
        <table>
          <thead><tr><th>数据集</th><th>版本</th><th>路由准确率</th><th>召回命中率</th><th>答案正确率</th><th>门禁</th></tr></thead>
          <tbody>{RUNS.map((row) => <tr key={row.join("-")}>{row.map((cell) => <td key={cell}>{cell}</td>)}</tr>)}</tbody>
        </table>
      </section>
    </div>
  );
}