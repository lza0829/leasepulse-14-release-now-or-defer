import React from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import Pools from "./pages/Pools";
import Clients from "./pages/Clients";
import Solicit from "./pages/Solicit";
import Leases from "./pages/Leases";
import Renew from "./pages/Renew";
import Expire from "./pages/Expire";
import Nak from "./pages/Nak";
import Half from "./pages/Half";
import Policy from "./pages/Policy";
import Occupancy from "./pages/Occupancy";
import Events from "./pages/Events";
import Verify from "./pages/Verify";

const links = [
  ["/", "网段池"],
  ["/clients", "客户端签"],
  ["/solicit", "索址单"],
  ["/leases", "授址簿"],
  ["/renew", "续租鼓"],
  ["/expire", "到期镰"],
  ["/nak", "拒授壁"],
  ["/half", "半协商"],
  ["/policy", "脉钉板"],
  ["/occupancy", "占用映"],
  ["/events", "脉迹卷"],
  ["/verify", "授占合缝"],
];

export default function App() {
  return (
    <div className="shell">
      <div className="glow" aria-hidden />
      <aside className="rail">
        <div className="brand">
          <div className="brand-kicker">LEASE · PULSE</div>
          <h1 className="brand-title">址租脉</h1>
          <p className="brand-lead">地址要先协商再绑定。续租听 T1/T2，到期收回池里，占用映得跟授址簿对得上。</p>
        </div>
        <nav className="nav">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => (isActive ? "on" : "")}>
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="main">
        <Routes>
          <Route path="/" element={<Pools />} />
          <Route path="/clients" element={<Clients />} />
          <Route path="/solicit" element={<Solicit />} />
          <Route path="/leases" element={<Leases />} />
          <Route path="/renew" element={<Renew />} />
          <Route path="/expire" element={<Expire />} />
          <Route path="/nak" element={<Nak />} />
          <Route path="/half" element={<Half />} />
          <Route path="/policy" element={<Policy />} />
          <Route path="/occupancy" element={<Occupancy />} />
          <Route path="/events" element={<Events />} />
          <Route path="/verify" element={<Verify />} />
        </Routes>
      </main>
    </div>
  );
}
