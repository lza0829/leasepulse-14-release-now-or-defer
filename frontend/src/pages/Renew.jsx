import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Renew() {
  const [leases, setLeases] = useState([]);
  const [logs, setLogs] = useState([]);
  const [lid, setLid] = useState(1);
  const [kind, setKind] = useState("T1");
  const [msg, setMsg] = useState("");
  const load = async () => { setLeases(await api.leases()); setLogs(await api.renewals()); };
  useEffect(() => { load().catch(console.error); }, []);
  return (
    <div className="page">
      <h1>续租鼓</h1>
      <p className="lead">按 T1 / T2 / 提前 续租。脉钉板若关掉提前续，提前种类会被拒。</p>
      <div className="panel">
        <div className="row">
          <label>租约ID
            <select value={lid} onChange={(e) => setLid(+e.target.value)}>
              {leases.map((l) => <option key={l.id} value={l.id}>{l.id} · {l.ip} · {l.state}</option>)}
            </select>
          </label>
          <label>种类
            <select value={kind} onChange={(e) => setKind(e.target.value)}>
              <option>T1</option><option>T2</option><option>提前</option>
            </select>
          </label>
          <button onClick={async () => { setMsg(formatResult(await api.renew({ 租约ID: lid, 种类: kind }))); await load(); }}>续租</button>
          <button className="secondary" onClick={load}>刷新</button>
        </div>
        {msg && <div className="msg">{msg}</div>}
      </div>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>租约</th><th>种类</th><th>结果</th><th>说明</th><th>时间</th></tr></thead>
          <tbody>
            {logs.map((r) => (
              <tr key={r.id}><td>{r.id}</td><td>{r.lease_id}</td><td>{r.kind}</td><td>{r.result}</td><td>{r.detail}</td><td>{r.at}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
