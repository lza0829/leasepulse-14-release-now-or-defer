from __future__ import annotations
from app.db import db
from app.services.common import add_seconds, ip_from_pool, now, row, rows


def log(conn, kind: str, detail: str) -> None:
    conn.execute("INSERT INTO events(kind, detail, at) VALUES (?,?,?)", (kind, detail, now()))


def policy(conn) -> dict:
    return row(conn.execute("SELECT * FROM policy WHERE id=1").fetchone())


# ---- 释址生效口 ----------------------------------------------------------
# 只有两档：
#   当拍释放：释址即结束生效绑定、占用映该号已空，原到期前允许未绑定客户端 Offer。
#   预约释意：原到期前授址侧仍按生效占号（占用映仍占），不得 Offer；
#             越过原到期后才落成已释址、占用映空、可 Offer。
# 每笔释址在落账时抄下当前档与租约原到期，之后不随口翻转；口只影响新释址。
RELEASE_LIVE = "当拍释放"
RELEASE_DEFERRED = "预约释意"
RELEASE_MODES = (RELEASE_LIVE, RELEASE_DEFERRED)

# 授址簿里仍算生效占号的租约态；释意预约在原到期前也按占号算。
ACTIVE_LEASE_STATES = ("绑定", "续租中", "将到期")
OCCUPYING_LEASE_STATES = ACTIVE_LEASE_STATES + ("释意预约",)
OCCUPYING_SQL = "('绑定','续租中','将到期','释意预约')"  # 生效占号全集，供 SQL 复用
RELEASED_LEASE_STATES = ("已释址", "已回收")


def _release_port_row(conn) -> dict:
    r = conn.execute("SELECT * FROM release_mode WHERE id=1").fetchone()
    if not r:
        conn.execute(
            "INSERT INTO release_mode(id, mode, at) VALUES (1,?,?)",
            (RELEASE_LIVE, now()),
        )
        r = conn.execute("SELECT * FROM release_mode WHERE id=1").fetchone()
    return row(r)


def _release_rows(conn) -> list[dict]:
    return rows(
        conn.execute(
            """SELECT rl.id, rl.lease_id, rl.client_id, rl.pool_id, rl.ip,
                      rl.orig_expire_at, rl.mode, rl.at,
                      l.state AS lease_state
               FROM releases rl JOIN leases l ON l.id = rl.lease_id
               ORDER BY rl.id DESC"""
        ).fetchall()
    )


def settle_releases(conn) -> None:
    """把已过原到期的预约释意落成真正的释址；当拍释放落账时已即时生效。"""
    ts = now()
    for rel in conn.execute(
        "SELECT * FROM releases WHERE mode=? AND orig_expire_at<=?",
        (RELEASE_DEFERRED, ts),
    ).fetchall():
        lease = row(conn.execute("SELECT * FROM leases WHERE id=?", (rel["lease_id"],)).fetchone())
        if not lease or lease["state"] == "已回收":
            continue
        if lease["state"] != "已释址":
            conn.execute("UPDATE leases SET state='已释址' WHERE id=?", (rel["lease_id"],))
            conn.execute(
                "UPDATE occupancy SET state='空', lease_id=NULL, client_mac=NULL, at=? WHERE ip=?",
                (ts, rel["ip"]),
            )
            log(conn, "释址", f"预约释意越原到期落成 lease={rel['lease_id']} ip={rel['ip']}")


def _release_port_payload(conn) -> dict:
    port = _release_port_row(conn)
    rels = _release_rows(conn)
    return {
        "档": port["mode"],
        "释义": "当拍释放：释址即释放主机号" if port["mode"] == RELEASE_LIVE else "预约释意：原到期前仍占号，越过原到期才释放",
        "可拨档": list(RELEASE_MODES),
        "释址笔数": len(rels),
        "钉于": port["at"],
        "释址账": rels,
    }


def get_release_port() -> dict:
    with db() as conn:
        settle_releases(conn)
        return _release_port_payload(conn)


def set_release_port(mode: str) -> dict:
    if mode not in RELEASE_MODES:
        raise ValueError("释址生效口只认「当拍释放」或「预约释意」两档")
    with db() as conn:
        settle_releases(conn)
        conn.execute("UPDATE release_mode SET mode=?, at=? WHERE id=1", (mode, now()))
        log(conn, "释址口", f"拨档 → {mode}")
        payload = _release_port_payload(conn)
        conn.commit()
        return payload


def release_lease(lease_id: int) -> dict:
    """授址簿主动释址入口。一笔释址只按落账时抄下的档生效一次。"""
    with db() as conn:
        settle_releases(conn)
        lease = row(conn.execute("SELECT * FROM leases WHERE id=?", (lease_id,)).fetchone())
        if not lease:
            raise ValueError("无此租约")
        if lease["state"] in RELEASED_LEASE_STATES:
            raise ValueError("该租约已离开生效绑定，不能重复释址")
        if conn.execute("SELECT 1 FROM releases WHERE lease_id=?", (lease_id,)).fetchone():
            raise ValueError("该租约已有释址账，同一次释址只许一种生效")
        ts = now()
        if lease["expire_at"] <= ts:
            raise ValueError("租约已过原到期，应走到期镰回收，不得倒用主动释址口")
        if lease["state"] not in ACTIVE_LEASE_STATES:
            raise ValueError(f"租约态 {lease['state']} 不在生效绑定，不能释址")
        mode = _release_port_row(conn)["mode"]
        conn.execute(
            """INSERT INTO releases(lease_id, client_id, pool_id, ip, orig_expire_at, mode, at)
               VALUES (?,?,?,?,?,?,?)""",
            (lease_id, lease["client_id"], lease["pool_id"], lease["ip"], lease["expire_at"], mode, ts),
        )
        if mode == RELEASE_LIVE:
            conn.execute("UPDATE leases SET state='已释址' WHERE id=?", (lease_id,))
            conn.execute(
                "UPDATE occupancy SET state='空', lease_id=NULL, client_mac=NULL, at=? WHERE ip=?",
                (ts, lease["ip"]),
            )
            log(conn, "释址", f"当拍释放 lease={lease_id} ip={lease['ip']} 原到期={lease['expire_at']}")
        else:
            # 预约释意：原到期前仍是生效占号，占用映不动，到期后才由 settle_releases 落成。
            conn.execute("UPDATE leases SET state='释意预约' WHERE id=?", (lease_id,))
            log(conn, "释址", f"预约释意 lease={lease_id} ip={lease['ip']} 原到期={lease['expire_at']}")
        return {
            "结果": "完成",
            "租约ID": lease_id,
            "IP": lease["ip"],
            "原到期": lease["expire_at"],
            "释址档": mode,
            "生效": "已释放" if mode == RELEASE_LIVE else "原到期前仍占号",
        }


def list_releases() -> list[dict]:
    with db() as conn:
        settle_releases(conn)
        return _release_rows(conn)


def list_pools() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM pools ORDER BY id").fetchall())


def list_clients() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM clients ORDER BY id").fetchall())


def list_offers() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM offers ORDER BY id DESC").fetchall())


def list_leases() -> list[dict]:
    with db() as conn:
        settle_releases(conn)
        base = rows(
            conn.execute(
                """SELECT l.*, rl.mode AS release_mode, rl.orig_expire_at AS release_orig_expire_at,
                          rl.at AS release_at
                   FROM leases l LEFT JOIN releases rl ON rl.lease_id = l.id
                   ORDER BY l.id DESC"""
            ).fetchall()
        )
        return base


def list_renewals() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM renewals ORDER BY id DESC").fetchall())


def list_naks() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM naks ORDER BY id DESC").fetchall())


def list_half() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM half_nego ORDER BY id DESC").fetchall())


def list_occupancy() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM occupancy ORDER BY ip").fetchall())


def list_events() -> list[dict]:
    with db() as conn:
        return rows(conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT 80").fetchall())


def get_policy() -> dict:
    with db() as conn:
        return policy(conn)


def set_policy(fields: dict) -> dict:
    allowed = {"lease_sec", "t1_ratio", "t2_ratio", "early_renew", "sticky_ip", "conflict_probe", "stop_grant"}
    vals = {k: v for k, v in fields.items() if k in allowed}
    if not vals:
        raise ValueError("无有效字段")
    sets = ", ".join(f"{k}=?" for k in vals)
    with db() as conn:
        conn.execute(f"UPDATE policy SET {sets} WHERE id=1", tuple(vals.values()))
        log(conn, "脉钉", str(vals))
        return policy(conn)


def _used_hosts(conn, pool) -> set[int]:
    pool_id = pool["id"]
    used = set()
    for r in conn.execute(
        f"SELECT ip FROM leases WHERE pool_id=? AND state IN {OCCUPYING_SQL}",
        (pool_id,),
    ):
        used.add(int(r["ip"].rsplit(".", 1)[-1]))
    for r in conn.execute(
        "SELECT ip FROM offers WHERE pool_id=? AND state='待确认'",
        (pool_id,),
    ):
        used.add(int(r["ip"].rsplit(".", 1)[-1]))
    for r in conn.execute(
        "SELECT ip FROM occupancy WHERE state IN ('占用','冲突')",
    ):
        if r["ip"].startswith(pool["network"] + "."):
            used.add(int(r["ip"].rsplit(".", 1)[-1]))
    return used


def _pick_ip(conn, pool: dict, client: dict) -> str | None:
    pol = policy(conn)
    used = _used_hosts(conn, pool)
    if pol.get("sticky_ip") == "是":
        last = row(
            conn.execute(
                "SELECT ip FROM leases WHERE client_id=? AND pool_id=? ORDER BY id DESC LIMIT 1",
                (client["id"], pool["id"]),
            ).fetchone()
        )
        if last:
            host = int(last["ip"].rsplit(".", 1)[-1])
            if host not in used and pool["start_host"] <= host <= pool["end_host"]:
                return last["ip"]
    for host in range(pool["start_host"], pool["end_host"] + 1):
        if host not in used:
            return ip_from_pool(pool["network"], host)
    return None


def discover(client_id: int, xid: str) -> dict:
    with db() as conn:
        pol = policy(conn)
        if pol.get("stop_grant") == "是":
            conn.execute(
                "INSERT INTO naks(client_id, reason, at) VALUES (?,?,?)",
                (client_id, "止授中拒 Discover", now()),
            )
            log(conn, "拒授", f"client={client_id} 止授")
            return {"结果": "拒授", "说明": "止授中"}
        client = row(conn.execute("SELECT * FROM clients WHERE id=?", (client_id,)).fetchone())
        if not client:
            raise ValueError("无此客户端")
        pool_id = client["preferred_pool_id"] or 1
        pool = row(conn.execute("SELECT * FROM pools WHERE id=?", (pool_id,)).fetchone())
        ip = _pick_ip(conn, pool, client)
        if not ip:
            conn.execute(
                "INSERT INTO naks(client_id, reason, at) VALUES (?,?,?)",
                (client_id, "池耗尽", now()),
            )
            log(conn, "拒授", f"池耗尽 client={client_id}")
            return {"结果": "拒授", "说明": "池耗尽"}
        if pol.get("conflict_probe") == "是":
            # demo: host ending with 9 treated as conflict
            if ip.endswith(".9"):
                alt = _pick_ip(conn, pool, client)
                # mark .9 used fictively by inserting a phantom occupancy without lease
                conn.execute(
                    "INSERT OR REPLACE INTO occupancy(ip, lease_id, client_mac, state, at) VALUES (?,?,?,?,?)",
                    (ip, None, "冲突探测", "冲突", now()),
                )
                used = _used_hosts(conn, pool)
                used.add(int(ip.rsplit(".", 1)[-1]))
                ip = None
                for host in range(pool["start_host"], pool["end_host"] + 1):
                    if host not in used:
                        ip = ip_from_pool(pool["network"], host)
                        break
                if not ip:
                    return {"结果": "拒授", "说明": "冲突后无空闲"}
        cur = conn.execute(
            "INSERT INTO offers(client_id, pool_id, ip, xid, state, at) VALUES (?,?,?,?,?,?)",
            (client_id, pool["id"], ip, xid, "待确认", now()),
        )
        oid = cur.lastrowid
        conn.execute(
            "INSERT INTO half_nego(client_id, offer_id, stage, state, at) VALUES (?,?,?,?,?)",
            (client_id, oid, "已Offer待Request", "进行中", now()),
        )
        log(conn, "索址", f"Discover→Offer {ip} xid={xid}")
        return {"结果": "完成", "OfferID": oid, "IP": ip, "XID": xid}


def request_ack(offer_id: int, requested_ip: str | None = None) -> dict:
    with db() as conn:
        pol = policy(conn)
        if pol.get("stop_grant") == "是":
            return {"结果": "拒授", "说明": "止授中"}
        off = row(conn.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone())
        if not off or off["state"] != "待确认":
            raise ValueError("无有效 Offer")
        req_ip = requested_ip or off["ip"]
        if req_ip != off["ip"]:
            conn.execute(
                "INSERT INTO naks(client_id, reason, at) VALUES (?,?,?)",
                (off["client_id"], f"Request地址{req_ip}与Offer不符", now()),
            )
            conn.execute("UPDATE offers SET state='作废' WHERE id=?", (offer_id,))
            conn.execute(
                "UPDATE half_nego SET state='失败' WHERE offer_id=? AND state='进行中'",
                (offer_id,),
            )
            log(conn, "拒授", f"NAK offer={offer_id}")
            return {"结果": "拒授", "说明": "Request与Offer不符"}
        occ = row(conn.execute("SELECT * FROM occupancy WHERE ip=?", (off["ip"],)).fetchone())
        held = conn.execute(
            f"SELECT 1 FROM leases WHERE ip=? AND state IN {OCCUPYING_SQL} LIMIT 1",
            (off["ip"],),
        ).fetchone()
        if held or (occ and occ["state"] in ("占用", "冲突")):
            # 生效占号（含预约释意原到期前仍占）挡 Ack
            conn.execute(
                "INSERT INTO naks(client_id, reason, at) VALUES (?,?,?)",
                (off["client_id"], f"Request地址{off['ip']}仍被占用", now()),
            )
            conn.execute("UPDATE offers SET state='作废' WHERE id=?", (offer_id,))
            conn.execute(
                "UPDATE half_nego SET state='失败' WHERE offer_id=? AND state='进行中'",
                (offer_id,),
            )
            log(conn, "拒授", f"NAK offer={offer_id} ip={off['ip']} 仍占")
            return {"结果": "拒授", "说明": "Request地址仍被占用"}
        lease_sec = int(pol["lease_sec"])
        t1 = int(lease_sec * float(pol["t1_ratio"]))
        t2 = int(lease_sec * float(pol["t2_ratio"]))
        t0 = now()
        cur = conn.execute(
            """INSERT INTO leases(client_id, pool_id, ip, state, bound_at, t1_at, t2_at, expire_at, xid)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                off["client_id"],
                off["pool_id"],
                off["ip"],
                "绑定",
                t0,
                add_seconds(t0, t1),
                add_seconds(t0, t2),
                add_seconds(t0, lease_sec),
                off["xid"],
            ),
        )
        lid = cur.lastrowid
        client = row(conn.execute("SELECT * FROM clients WHERE id=?", (off["client_id"],)).fetchone())
        conn.execute(
            "INSERT OR REPLACE INTO occupancy(ip, lease_id, client_mac, state, at) VALUES (?,?,?,?,?)",
            (off["ip"], lid, client["mac"], "占用", t0),
        )
        conn.execute("UPDATE offers SET state='已Ack' WHERE id=?", (offer_id,))
        conn.execute(
            "UPDATE half_nego SET state='完成' WHERE offer_id=? AND state='进行中'",
            (offer_id,),
        )
        log(conn, "授址", f"Ack lease={lid} ip={off['ip']}")
        return {"结果": "完成", "租约ID": lid, "IP": off["ip"]}


def renew(lease_id: int, kind: str = "T1") -> dict:
    with db() as conn:
        settle_releases(conn)
        pol = policy(conn)
        lease = row(conn.execute("SELECT * FROM leases WHERE id=?", (lease_id,)).fetchone())
        if not lease or lease["state"] in RELEASED_LEASE_STATES or lease["state"] == "释意预约":
            raise ValueError("无有效租约")
        if pol.get("early_renew") == "否" and kind == "提前":
            conn.execute(
                "INSERT INTO renewals(lease_id, kind, result, detail, at) VALUES (?,?,?,?,?)",
                (lease_id, kind, "拒绝", "禁止提前续租", now()),
            )
            log(conn, "续租", f"拒提前 lease={lease_id}")
            return {"结果": "拒绝", "说明": "禁止提前续租"}
        if pol.get("stop_grant") == "是" and lease["state"] == "绑定":
            # stop_grant blocks new grants; renew of bound still allowed unless we say otherwise
            pass
        lease_sec = int(pol["lease_sec"])
        t1 = int(lease_sec * float(pol["t1_ratio"]))
        t2 = int(lease_sec * float(pol["t2_ratio"]))
        t0 = now()
        conn.execute(
            "UPDATE leases SET state='续租中', bound_at=?, t1_at=?, t2_at=?, expire_at=? WHERE id=?",
            (t0, add_seconds(t0, t1), add_seconds(t0, t2), add_seconds(t0, lease_sec), lease_id),
        )
        conn.execute(
            "UPDATE leases SET state='绑定' WHERE id=?",
            (lease_id,),
        )
        conn.execute(
            "INSERT INTO renewals(lease_id, kind, result, detail, at) VALUES (?,?,?,?,?)",
            (lease_id, kind, "成功", f"新到期 {add_seconds(t0, lease_sec)}", t0),
        )
        log(conn, "续租", f"lease={lease_id} kind={kind}")
        return {"结果": "完成", "租约ID": lease_id, "到期": add_seconds(t0, lease_sec)}


def expire_reclaim(lease_id: int) -> dict:
    with db() as conn:
        settle_releases(conn)
        lease = row(conn.execute("SELECT * FROM leases WHERE id=?", (lease_id,)).fetchone())
        if not lease:
            raise ValueError("无此租约")
        if lease["state"] == "已释址":
            raise ValueError("该租约已经主动释址，不得用到期镰代替释址口")
        if lease["state"] == "释意预约":
            raise ValueError("预约释意仍未到原到期，占号不动；越过原到期后自动落成释址")
        if lease["state"] == "已回收":
            raise ValueError("该租约已回收")
        conn.execute("UPDATE leases SET state='已回收' WHERE id=?", (lease_id,))
        conn.execute(
            "UPDATE occupancy SET state='空', lease_id=NULL, client_mac=NULL, at=? WHERE ip=?",
            (now(), lease["ip"]),
        )
        log(conn, "回收", f"lease={lease_id} ip={lease['ip']}")
        return {"结果": "完成", "IP": lease["ip"]}


def abandon_half(half_id: int) -> dict:
    with db() as conn:
        h = row(conn.execute("SELECT * FROM half_nego WHERE id=?", (half_id,)).fetchone())
        if not h or h["state"] != "进行中":
            raise ValueError("无进行中半协商")
        if h["offer_id"]:
            conn.execute("UPDATE offers SET state='作废' WHERE id=?", (h["offer_id"],))
        conn.execute("UPDATE half_nego SET state='已放弃' WHERE id=?", (half_id,))
        log(conn, "半协商", f"放弃 half={half_id}")
        return {"结果": "完成"}


def verify_snapshot() -> dict:
    with db() as conn:
        settle_releases(conn)
        leases = rows(
            conn.execute(
                f"SELECT id, ip, state, client_id FROM leases WHERE state IN {OCCUPYING_SQL}"
            ).fetchall()
        )
        occ = rows(conn.execute("SELECT * FROM occupancy").fetchall())
        occ_ips = {o["ip"] for o in occ if o["state"] == "占用"}
        lease_ips = {l["ip"] for l in leases}
        return {
            "授址绑定数": len(leases),
            "占用数": len(occ_ips),
            "仅授址有": sorted(lease_ips - occ_ips),
            "仅占用有": sorted(occ_ips - lease_ips),
            "对齐": lease_ips == occ_ips,
        }
