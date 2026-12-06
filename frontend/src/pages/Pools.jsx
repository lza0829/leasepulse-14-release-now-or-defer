import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Pools() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.pools().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>网段池</h1>
      <p className="lead">可分配主机号段与网关。索址时从客户端首选池里挑空闲地址。</p>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>名称</th><th>网段</th><th>主机号</th><th>网关</th><th>备注</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}><td>{r.id}</td><td>{r.name}</td><td>{r.network}.0</td><td>{r.start_host}–{r.end_host}</td><td>{r.gateway}</td><td>{r.note}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
