const base = "/api";

async function req(path, opts) {
  const r = await fetch(base + path, {
    headers: { "Content-Type": "application/json", ...(opts?.headers || {}) },
    ...opts,
  });
  const text = await r.text();
  let data;
  try { data = text ? JSON.parse(text) : null; } catch { data = { raw: text }; }
  if (!r.ok) throw new Error((data && (data.detail || data.说明)) || r.statusText);
  return data;
}

export const api = {
  pools: () => req("/网段池"),
  clients: () => req("/客户端签"),
  offers: () => req("/索址单"),
  discover: (body) => req("/索址单/discover", { method: "POST", body: JSON.stringify(body) }),
  request: (body) => req("/索址单/request", { method: "POST", body: JSON.stringify(body) }),
  leases: () => req("/授址簿"),
  releasePort: () => req("/授址簿/释址口"),
  setReleasePort: (档) => req("/授址簿/释址口", { method: "POST", body: JSON.stringify({ 档 }) }),
  release: (id) => req("/授址簿/释址", { method: "POST", body: JSON.stringify({ ID: id }) }),
  releases: () => req("/授址簿/释址账"),
  renewals: () => req("/续租鼓"),
  renew: (body) => req("/续租鼓/续", { method: "POST", body: JSON.stringify(body) }),
  reclaim: (id) => req("/到期镰/回收", { method: "POST", body: JSON.stringify({ ID: id }) }),
  naks: () => req("/拒授壁"),
  half: () => req("/半协商"),
  halfAbort: (id) => req("/半协商/放弃", { method: "POST", body: JSON.stringify({ ID: id }) }),
  policy: () => req("/脉钉板"),
  setPolicy: (body) => req("/脉钉板", { method: "POST", body: JSON.stringify(body) }),
  occupancy: () => req("/占用映"),
  events: () => req("/脉迹卷"),
  verify: () => req("/授占合缝"),
  health: () => req("/健康"),
};
