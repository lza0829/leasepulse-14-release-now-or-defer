import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Expire() {
  const [rows, setRows] = useState([]);
  const [lid, setLid] = useState(1);
  const [msg, setMsg] = useState("");
  const load = async () => setRows(await api.leases());
  useEffect(() => { load().catch(console.error); }, []);
  return (
    <div className="page">
      <h1>到期镰</h1>
      <p className="lead">回收后地址离开占用映，可再被索址挑走。</p>
      <div className="panel">
        <div className="row">
          <label>租约ID<input type="number" value={lid} onChange={(e) => setLid(+e.target.value || 0)} /></label>
          <button onClick={async () => { setMsg(formatResult(await api.reclaim(lid))); await load(); }}>回收</button>
          <button className="secondary" onClick={load}>刷新</button>
        </div>
        {msg && <div className="msg">{msg}</div>}
      </div>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>IP</th><th>态</th><th>到期</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.ip}</td><td>{r.state}</td><td>{r.expire_at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
