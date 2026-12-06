import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Leases() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.leases().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>授址簿</h1>
      <p className="lead">已绑定租约与 T1/T2/到期。续租鼓和到期镰都认这里的 ID。</p>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>客户端</th><th>IP</th><th>态</th><th>绑定</th><th>T1</th><th>T2</th><th>到期</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}><td>{r.id}</td><td>{r.client_id}</td><td>{r.ip}</td><td>{r.state}</td><td>{r.bound_at}</td><td>{r.t1_at}</td><td>{r.t2_at}</td><td>{r.expire_at}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
