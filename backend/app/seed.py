from __future__ import annotations
from app.db import db, init_schema
from app.services.common import add_seconds, now


def seed_if_empty() -> None:
    init_schema()
    with db() as conn:
        # 释址生效口默认档：当拍释放（与种子租约无关，老库也补上）
        if not conn.execute("SELECT COUNT(*) AS c FROM release_mode").fetchone()["c"]:
            conn.execute(
                "INSERT INTO release_mode(id, mode, at) VALUES (1,?,?)",
                ("当拍释放", now()),
            )
        n = conn.execute("SELECT COUNT(*) AS c FROM pools").fetchone()["c"]
        if n:
            return
        conn.execute(
            "INSERT INTO pools(id, name, network, start_host, end_host, gateway, note) VALUES (1,?,?,?,?,?,?)",
            ("甲段", "10.33.0", 10, 40, "10.33.0.1", "办公段"),
        )
        conn.execute(
            "INSERT INTO pools(id, name, network, start_host, end_host, gateway, note) VALUES (2,?,?,?,?,?,?)",
            ("乙段", "10.33.8", 10, 30, "10.33.8.1", "旁路段"),
        )
        conn.execute(
            "INSERT INTO clients(id, mac, hostname, preferred_pool_id, note) VALUES (1,?,?,?,?)",
            ("aa:33:01:00:00:01", "端甲-1", 1, "种子客户端"),
        )
        conn.execute(
            "INSERT INTO clients(id, mac, hostname, preferred_pool_id, note) VALUES (2,?,?,?,?)",
            ("aa:33:01:00:00:02", "端甲-2", 1, "同池第二端"),
        )
        conn.execute(
            "INSERT INTO clients(id, mac, hostname, preferred_pool_id, note) VALUES (3,?,?,?,?)",
            ("bb:33:08:00:00:01", "端乙-1", 2, "乙段客户端"),
        )
        t0 = now()
        conn.execute(
            """INSERT INTO leases(id, client_id, pool_id, ip, state, bound_at, t1_at, t2_at, expire_at, xid)
               VALUES (1,1,1,'10.33.0.10','绑定',?,?,?,?,?)""",
            (t0, add_seconds(t0, 150), add_seconds(t0, 260), add_seconds(t0, 300), "seed-xid-1"),
        )
        conn.execute(
            "INSERT INTO occupancy(ip, lease_id, client_mac, state, at) VALUES (?,?,?,?,?)",
            ("10.33.0.10", 1, "aa:33:01:00:00:01", "占用", t0),
        )
        conn.execute(
            "INSERT INTO policy(id, lease_sec, t1_ratio, t2_ratio, early_renew, sticky_ip, conflict_probe, stop_grant) VALUES (1,300,0.5,0.875,'是','否','否','否')"
        )
        conn.execute(
            "INSERT INTO events(kind, detail, at) VALUES (?,?,?)",
            ("种子", "甲段已授 10.33.0.10 给端甲-1", t0),
        )
