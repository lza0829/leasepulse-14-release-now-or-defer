import React, { useEffect, useState } from "react";
import { api } from "../api";
import { formatResult } from "../format";

export default function Policy() {
  const [pol, setPol] = useState(null);
  const [leaseSec, setLeaseSec] = useState(300);
  const [t1, setT1] = useState(0.5);
  const [t2, setT2] = useState(0.875);
  const [early, setEarly] = useState("是");
  const [sticky, setSticky] = useState("否");
  const [probe, setProbe] = useState("否");
  const [stop, setStop] = useState("否");
  const [msg, setMsg] = useState("");
  const load = async () => {
    const p = await api.policy();
    setPol(p);
    setLeaseSec(p.lease_sec);
    setT1(p.t1_ratio);
    setT2(p.t2_ratio);
    setEarly(p.early_renew);
    setSticky(p.sticky_ip);
    setProbe(p.conflict_probe);
    setStop(p.stop_grant);
  };
  useEffect(() => {
    load().catch(console.error);
  }, []);
  return (
    <div className="page">
      <h1>脉钉板</h1>
      <p className="lead">租约时长与续租节奏。止授会挡住新 Discover/Ack；粘滞与冲突探测影响选址。</p>
      <div className="panel">
        <div className="row">
          <label>
            租约秒
            <input type="number" value={leaseSec} onChange={(e) => setLeaseSec(+e.target.value || 0)} />
          </label>
          <label>
            T1比例
            <input type="number" step="0.01" value={t1} onChange={(e) => setT1(+e.target.value || 0)} />
          </label>
          <label>
            T2比例
            <input type="number" step="0.01" value={t2} onChange={(e) => setT2(+e.target.value || 0)} />
          </label>
          <label>
            允许提前续
            <select value={early} onChange={(e) => setEarly(e.target.value)}>
              <option>是</option>
              <option>否</option>
            </select>
          </label>
          <label>
            粘滞地址
            <select value={sticky} onChange={(e) => setSticky(e.target.value)}>
              <option>否</option>
              <option>是</option>
            </select>
          </label>
          <label>
            冲突探测
            <select value={probe} onChange={(e) => setProbe(e.target.value)}>
              <option>否</option>
              <option>是</option>
            </select>
          </label>
          <label>
            止授
            <select value={stop} onChange={(e) => setStop(e.target.value)}>
              <option>否</option>
              <option>是</option>
            </select>
          </label>
          <button
            onClick={async () => {
              const r = await api.setPolicy({
                租约秒: leaseSec,
                T1比例: t1,
                T2比例: t2,
                允许提前续: early,
                粘滞地址: sticky,
                冲突探测: probe,
                止授: stop,
              });
              setMsg("已钉上 · " + formatResult(r));
              await load();
            }}
          >
            保存
          </button>
          <button className="secondary" onClick={load}>
            刷新
          </button>
        </div>
        {pol && (
          <div className="kpi">
            <div className="cell">
              <div className="n">{pol.lease_sec}</div>
              <div className="l">租约秒</div>
            </div>
            <div className="cell">
              <div className="n">{pol.t1_ratio}</div>
              <div className="l">T1</div>
            </div>
            <div className="cell">
              <div className="n">{pol.t2_ratio}</div>
              <div className="l">T2</div>
            </div>
            <div className="cell">
              <div className="n">{pol.early_renew}</div>
              <div className="l">提前续</div>
            </div>
            <div className="cell">
              <div className="n">{pol.sticky_ip}</div>
              <div className="l">粘滞</div>
            </div>
            <div className="cell">
              <div className="n">{pol.conflict_probe}</div>
              <div className="l">冲突探测</div>
            </div>
            <div className="cell">
              <div className="n">{pol.stop_grant}</div>
              <div className="l">止授</div>
            </div>
          </div>
        )}
        {msg && <div className="msg">{msg}</div>}
      </div>
    </div>
  );
}
