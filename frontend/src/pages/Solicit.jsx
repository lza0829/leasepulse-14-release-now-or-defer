import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Solicit() {
  const [clients, setClients] = useState([]);
  const [offers, setOffers] = useState([]);
  const [cid, setCid] = useState(2);
  const [xid, setXid] = useState("xid-" + Date.now().toString().slice(-6));
  const [oid, setOid] = useState("");
  const [reqIp, setReqIp] = useState("");
  const [msg, setMsg] = useState("");
  const load = async () => {
    setClients(await api.clients());
    setOffers(await api.offers());
  };
  useEffect(() => { load().catch(console.error); }, []);
  return (
    <div className="page">
      <h1>索址单</h1>
      <p className="lead">Discover 出 Offer，再 Request 才能 Ack 进授址簿。只走到 Offer 会留在半协商。</p>
      <div className="panel">
        <div className="row">
          <label>客户端ID
            <select value={cid} onChange={(e) => setCid(+e.target.value)}>
              {clients.map((c) => <option key={c.id} value={c.id}>{c.id} · {c.hostname}</option>)}
            </select>
          </label>
          <label>事务号<input value={xid} onChange={(e) => setXid(e.target.value)} /></label>
          <button onClick={async () => {
            const r = await api.discover({ 客户端ID: cid, 事务号: xid });
            setMsg(formatResult(r));
            if (r.OfferID) setOid(String(r.OfferID));
            if (r.IP) setReqIp(r.IP);
            await load();
          }}>Discover</button>
        </div>
        <div className="row">
          <label>OfferID<input value={oid} onChange={(e) => setOid(e.target.value)} /></label>
          <label>请求IP（可空=跟 Offer）<input value={reqIp} onChange={(e) => setReqIp(e.target.value)} /></label>
          <button onClick={async () => { setMsg(formatResult(await api.request({ OfferID: +oid, 请求IP: reqIp || null }))); await load(); }}>Request / Ack</button>
          <button className="secondary" onClick={load}>刷新</button>
        </div>
        {msg && <div className="msg">{msg}</div>}
      </div>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>客户端</th><th>池</th><th>IP</th><th>XID</th><th>态</th><th>时间</th></tr></thead>
          <tbody>
            {offers.map((r) => (
              <tr key={r.id}><td>{r.id}</td><td>{r.client_id}</td><td>{r.pool_id}</td><td>{r.ip}</td><td>{r.xid}</td><td>{r.state}</td><td>{r.at}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
