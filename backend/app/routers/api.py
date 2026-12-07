from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services import lease as svc

router = APIRouter()


class PolicyBody(BaseModel):
    租约秒: int | None = None
    T1比例: float | None = None
    T2比例: float | None = None
    允许提前续: str | None = None
    粘滞地址: str | None = None
    冲突探测: str | None = None
    止授: str | None = None


class DiscoverBody(BaseModel):
    客户端ID: int
    事务号: str = "xid-demo"


class RequestBody(BaseModel):
    OfferID: int
    请求IP: str | None = None


class RenewBody(BaseModel):
    租约ID: int
    种类: str = "T1"


class IdBody(BaseModel):
    ID: int


class ReleaseModeBody(BaseModel):
    档: str


@router.get("/网段池")
def pools():
    return svc.list_pools()


@router.get("/客户端签")
def clients():
    return svc.list_clients()


@router.get("/索址单")
def offers():
    return svc.list_offers()


@router.post("/索址单/discover")
def discover(body: DiscoverBody):
    try:
        return svc.discover(body.客户端ID, body.事务号)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/索址单/request")
def request_ack(body: RequestBody):
    try:
        return svc.request_ack(body.OfferID, body.请求IP)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/授址簿")
def leases():
    return svc.list_leases()


@router.get("/授址簿/释址口")
def release_port():
    return svc.get_release_port()


@router.post("/授址簿/释址口")
def release_port_set(body: ReleaseModeBody):
    try:
        return svc.set_release_port(body.档)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/授址簿/释址")
def release_lease(body: IdBody):
    """主动释址入口：分档生效，一笔只落一种。"""
    try:
        return svc.release_lease(body.ID)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/授址簿/释址账")
def releases():
    return svc.list_releases()


@router.get("/续租鼓")
def renewals():
    return svc.list_renewals()


@router.post("/续租鼓/续")
def renew(body: RenewBody):
    try:
        return svc.renew(body.租约ID, body.种类)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/到期镰")
def expire_view():
    return svc.list_leases()


@router.post("/到期镰/回收")
def reclaim(body: IdBody):
    try:
        return svc.expire_reclaim(body.ID)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/拒授壁")
def naks():
    return svc.list_naks()


@router.get("/半协商")
def half():
    return svc.list_half()


@router.post("/半协商/放弃")
def half_abort(body: IdBody):
    try:
        return svc.abandon_half(body.ID)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/脉钉板")
def policy_get():
    return svc.get_policy()


@router.post("/脉钉板")
def policy_set(body: PolicyBody):
    mapping = {
        "租约秒": "lease_sec",
        "T1比例": "t1_ratio",
        "T2比例": "t2_ratio",
        "允许提前续": "early_renew",
        "粘滞地址": "sticky_ip",
        "冲突探测": "conflict_probe",
        "止授": "stop_grant",
    }
    fields = {}
    for zh, en in mapping.items():
        v = getattr(body, zh)
        if v is not None:
            fields[en] = v
    try:
        return svc.set_policy(fields)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/占用映")
def occupancy():
    return svc.list_occupancy()


@router.get("/脉迹卷")
def events():
    return svc.list_events()


@router.get("/授占合缝")
def verify():
    return svc.verify_snapshot()
