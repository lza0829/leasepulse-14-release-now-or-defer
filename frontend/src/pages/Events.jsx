import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Events() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.events().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>脉迹卷</h1>
      <p className="lead">索址、授址、续租、回收、拒授的时间序。</p>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>种类</th><th>详情</th><th>时间</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.kind}</td><td>{r.detail}</td><td>{r.at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
