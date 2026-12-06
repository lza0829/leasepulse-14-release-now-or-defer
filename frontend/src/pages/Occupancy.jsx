import React, { useEffect, useState } from "react";
import { api } from "../api";

export default function Occupancy() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.occupancy().then(setRows).catch(console.error); }, []);
  return (
    <div className="page">
      <h1>占用映</h1>
      <p className="lead">实测占用。授占合缝用它和授址簿绑定集合对照。</p>
      <div className="panel">
        <table>
          <thead><tr><th>IP</th><th>租约</th><th>MAC</th><th>态</th><th>时间</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id}><td>{r.ip}</td><td>{r.lease_id}</td><td>{r.client_mac}</td><td>{r.state}</td><td>{r.at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
