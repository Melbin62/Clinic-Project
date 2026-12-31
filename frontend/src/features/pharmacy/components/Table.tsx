export default function Table({ head, rows }: { head: string[]; rows: React.ReactNode[][] }) {
  return (
    <table className="w-full text-left text-sm">
      <thead><tr className="border-b">{head.map((h) => <th key={h} className="p-2">{h}</th>)}</tr></thead>
      <tbody>
        {rows.map((row, i) => (
          <tr key={i} className="border-b">{row.map((cell, j) => <td key={j} className="p-2">{cell}</td>)}</tr>
        ))}
        {rows.length === 0 && <tr><td className="p-2 opacity-70" colSpan={head.length}>Nothing to show.</td></tr>}
      </tbody>
    </table>
  );
}