import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Nak() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.naks().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>拒授壁</h1>
      <p className="lead">池耗尽、止授、Request 与 Offer 不符等，都会在这里留下拒授迹。</p>
      <div className="panel">
        <table>
          <thead><tr><th>ID</th><th>客户端</th><th>原因</th><th>时间</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.client_id}</td><td>{r.reason}</td><td>{r.at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
