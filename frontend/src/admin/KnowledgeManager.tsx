const DOCS = [
  ["2026 年本科招生简章", "招生", "v3", "published", "2026-09-01"],
  ["选课与退课时间安排", "教务", "v2", "published", "2026-08-15"],
  ["图书馆与体育馆开放时间", "后勤", "v1", "published", "2026-01-10"],
  ["2027 年招生政策（草稿）", "招生", "v1", "review", "—"],
  ["旧版宿舍管理规定", "后勤", "v4", "archived", "2024-06-01"],
];

export default function KnowledgeManager() {
  return (
    <div className="admin-page">
      <section className="admin-panel">
        <div className="admin-panel-head"><h2>知识库治理</h2><span>12,840 文档 · 102,400 切片</span></div>
        <table>
          <thead><tr><th>标题</th><th>分类</th><th>版本</th><th>状态</th><th>生效时间</th></tr></thead>
          <tbody>{DOCS.map((row) => <tr key={row[0]}>{row.map((cell) => <td key={cell}>{cell}</td>)}</tr>)}</tbody>
        </table>
      </section>
    </div>
  );
}