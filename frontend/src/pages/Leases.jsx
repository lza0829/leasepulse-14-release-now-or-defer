import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Leases() {
  const [rows, setRows] = useState([]);
  const [port, setPort] = useState(null);
  const [mode, setMode] = useState("");
  const [lid, setLid] = useState("");
  const [rel, setRel] = useState(null);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [ls, p, rels] = await Promise.all([api.leases(), api.releasePort(), api.releases()]);
    setRows(ls);
    setPort(p);
    setMode(p.档);
    setRel(rels);
    if (lid === "") {
      const pick = ls.find((l) => l.state === "绑定" || l.state === "续租中") || ls[0];
      if (pick) setLid(String(pick.id));
    }
  };
  useEffect(() => {
    load().catch((e) => setErr(String(e.message || e)));
  }, []);

  const current = rows.find((r) => String(r.id) === String(lid));

  return (
    <div className="page">
      <h1>授址簿</h1>
      <p className="lead">
        已绑定租约与 T1/T2/到期。释址生效口只设两档：当拍释放、预约释意。授址簿主动释址是唯一入口，到期镰只做到期回收。
      </p>

      <div className="panel">
        <h2 className="sub">释址生效口</h2>
        {port ? (
          <>
            <div className="kpi">
              <div className="cell">
                <div className="n">{port.档}</div>
                <div className="l">当前档</div>
              </div>
              <div className="cell">
                <div className="n">{port.释址笔数}</div>
                <div className="l">释址笔数</div>
              </div>
            </div>
            <div className="row" style={{ marginTop: 12 }}>
              <label>
                拨档
                <select value={mode} onChange={(e) => setMode(e.target.value)}>
                  {(port.可拨档 || []).map((m) => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
              </label>
              <button
                className="secondary"
                onClick={async () => {
                  setErr("");
                  try {
                    const p = await api.setReleasePort(mode);
                    setMsg("释址口已拨 · " + formatResult(p));
                    await load();
                  } catch (e) {
                    setErr(String(e.message || e));
                  }
                }}
              >
                拨到所选档
              </button>
              <button className="secondary" onClick={() => load().catch((e) => setErr(String(e.message || e)))}>刷新</button>
            </div>
            <div className="hint">当前档：{port.释义}。拨档只影响新释址；已落账的释址不随口翻转。</div>
          </>
        ) : (
          <div className="seam-empty">载入中…</div>
        )}
      </div>

      <div className="panel">
        <h2 className="sub">主动释址</h2>
        <div className="row">
          <label>
            租约ID
            <select value={lid} onChange={(e) => setLid(e.target.value)}>
              {rows.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.id} · {l.ip} · {l.state}
                </option>
              ))}
            </select>
          </label>
          {current && (
            <div className="hint">
              抄录：租约 {current.id} · 主机 {current.ip} · 原到期 {current.expire_at}
              {current.release_mode ? ` · 已释（${current.release_mode}）` : ""}
            </div>
          )}
        </div>
        <div className="row">
          <button
            onClick={async () => {
              setErr("");
              try {
                const r = await api.release(+lid);
                setMsg(formatResult(r));
                await load();
              } catch (e) {
                setErr(String(e.message || e));
              }
            }}
          >
            释址
          </button>
        </div>
        {msg && <div className="msg">{msg}</div>}
        {err && <div className="msg bad">{err}</div>}
      </div>

      <div className="panel">
        <table>
          <thead>
            <tr>
              <th>ID</th><th>客户端</th><th>IP</th><th>态</th><th>绑定</th><th>T1</th><th>T2</th><th>到期</th><th>释址档</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td>{r.client_id}</td>
                <td>{r.ip}</td>
                <td>{r.state}</td>
                <td>{r.bound_at}</td>
                <td>{r.t1_at}</td>
                <td>{r.t2_at}</td>
                <td>{r.expire_at}</td>
                <td>{r.release_mode || ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="panel">
        <h2 className="sub">释址账</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th><th>租约</th><th>客户端</th><th>IP</th><th>原到期</th><th>档</th><th>释址时间</th><th>租约态</th>
            </tr>
          </thead>
          <tbody>
            {(rel || []).map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td>{r.lease_id}</td>
                <td>{r.client_id}</td>
                <td>{r.ip}</td>
                <td>{r.orig_expire_at}</td>
                <td>{r.mode}</td>
                <td>{r.at}</td>
                <td>{r.lease_state}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
