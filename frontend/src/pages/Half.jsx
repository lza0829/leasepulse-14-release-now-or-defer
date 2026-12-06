import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Half() {
  const [rows, setRows] = useState([]);
  const [hid, setHid] = useState(1);
  const [msg, setMsg] = useState("");
  const load = async () => setRows(await api.half());
  useEffect(() => { load().catch(console.error); }, []);
  return (
    <div className="page">
      <h1>半协商</h1>
      <p className="lead">停在已 Offer、未 Request。放弃会作废对应 Offer。</p>
      <div className="panel">
        <div className="row">
          <label>半协商ID<input type="number" value={hid} onChange={(e) => setHid(+e.target.value || 0)} /></label>
          <button onClick={async () => { setMsg(formatResult(await api.halfAbort(hid))); await load(); }}>放弃</button>
          <button className="secondary" onClick={load}>刷新</button>
        </div>
        {msg && <div className="msg">{msg}</div>}
      </div>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>客户端</th><th>Offer</th><th>阶段</th><th>态</th><th>时间</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.client_id}</td><td>{r.offer_id}</td><td>{r.stage}</td><td>{r.state}</td><td>{r.at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
