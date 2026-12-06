import React, { useEffect, useState } from "react";
import { api } from "../api";

function ChipList({ title, items, tone }) {
  return (
    <div className={`seam-block ${tone || ""}`}>
      <div className="seam-title">{title}</div>
      {items.length === 0 ? (
        <div className="seam-empty">无</div>
      ) : (
        <div className="seam-chips">
          {items.map((ip) => (
            <span key={ip} className="chip">{ip}</span>
          ))}
        </div>
      )}
    </div>
  );
}

export default function Verify() {
  const [v, setV] = useState(null);
  const load = async () => setV(await api.verify());
  useEffect(() => {
    load().catch(console.error);
  }, []);
  const ok = v?.对齐;
  return (
    <div className="page">
      <h1>授占合缝</h1>
      <p className="lead">
        把授址簿里仍绑定的地址集合，和占用映里仍标占用的地址集合并在一起看。合缝则两边集合一致；撕裂时分别列出仅授址有、仅占用有。
      </p>
      <div className="panel">
        <div className="row">
          <button className="secondary" onClick={load}>重算合缝</button>
          {v && (
            <span className={`seam-badge ${ok ? "ok" : "bad"}`}>
              {ok ? "合缝" : "撕裂"}
            </span>
          )}
        </div>
        {v && (
          <div className="kpi" style={{ marginTop: 12 }}>
            <div className="cell">
              <div className="n">{v.授址绑定数}</div>
              <div className="l">授址绑定</div>
            </div>
            <div className="cell">
              <div className="n">{v.占用数}</div>
              <div className="l">占用映占用</div>
            </div>
            <div className="cell">
              <div className="n">{(v.仅授址有 || []).length}</div>
              <div className="l">仅授址有</div>
            </div>
            <div className="cell">
              <div className="n">{(v.仅占用有 || []).length}</div>
              <div className="l">仅占用有</div>
            </div>
          </div>
        )}
      </div>
      {v && (
        <div className="panel seam-grid">
          <ChipList title="仅在授址簿" items={v.仅授址有 || []} tone="warn" />
          <ChipList title="仅在占用映" items={v.仅占用有 || []} tone="danger" />
        </div>
      )}
    </div>
  );
}
