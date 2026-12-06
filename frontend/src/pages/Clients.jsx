import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Clients() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.clients().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>客户端签</h1>
      <p className="lead">MAC 与主机名。索址单要先认到客户端，再走 Discover。</p>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>MAC</th><th>主机名</th><th>首选池</th><th>备注</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}><td>{r.id}</td><td>{r.mac}</td><td>{r.hostname}</td><td>{r.preferred_pool_id}</td><td>{r.note}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
