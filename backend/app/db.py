from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from app.config import DB_PATH


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def db():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_schema() -> None:
    with db() as conn:
        conn.executescript(
            '''
            CREATE TABLE IF NOT EXISTS pools(
              id INTEGER PRIMARY KEY,
              name TEXT NOT NULL,
              network TEXT NOT NULL,
              start_host INTEGER NOT NULL,
              end_host INTEGER NOT NULL,
              gateway TEXT NOT NULL,
              note TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS clients(
              id INTEGER PRIMARY KEY,
              mac TEXT NOT NULL UNIQUE,
              hostname TEXT NOT NULL,
              preferred_pool_id INTEGER REFERENCES pools(id),
              note TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS offers(
              id INTEGER PRIMARY KEY,
              client_id INTEGER NOT NULL REFERENCES clients(id),
              pool_id INTEGER NOT NULL REFERENCES pools(id),
              ip TEXT NOT NULL,
              xid TEXT NOT NULL,
              state TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS leases(
              id INTEGER PRIMARY KEY,
              client_id INTEGER NOT NULL REFERENCES clients(id),
              pool_id INTEGER NOT NULL REFERENCES pools(id),
              ip TEXT NOT NULL,
              state TEXT NOT NULL,
              bound_at TEXT NOT NULL,
              t1_at TEXT NOT NULL,
              t2_at TEXT NOT NULL,
              expire_at TEXT NOT NULL,
              xid TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS renewals(
              id INTEGER PRIMARY KEY,
              lease_id INTEGER NOT NULL REFERENCES leases(id),
              kind TEXT NOT NULL,
              result TEXT NOT NULL,
              detail TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS naks(
              id INTEGER PRIMARY KEY,
              client_id INTEGER NOT NULL REFERENCES clients(id),
              reason TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS half_nego(
              id INTEGER PRIMARY KEY,
              client_id INTEGER NOT NULL REFERENCES clients(id),
              offer_id INTEGER REFERENCES offers(id),
              stage TEXT NOT NULL,
              state TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS policy(
              id INTEGER PRIMARY KEY CHECK(id=1),
              lease_sec INTEGER NOT NULL,
              t1_ratio REAL NOT NULL,
              t2_ratio REAL NOT NULL,
              early_renew TEXT NOT NULL,
              sticky_ip TEXT NOT NULL,
              conflict_probe TEXT NOT NULL,
              stop_grant TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS occupancy(
              id INTEGER PRIMARY KEY,
              ip TEXT NOT NULL UNIQUE,
              lease_id INTEGER,
              client_mac TEXT,
              state TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events(
              id INTEGER PRIMARY KEY,
              kind TEXT NOT NULL,
              detail TEXT NOT NULL,
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS release_mode(
              id INTEGER PRIMARY KEY CHECK(id=1),
              mode TEXT NOT NULL CHECK(mode IN ('当拍释放','预约释意')),
              at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS releases(
              id INTEGER PRIMARY KEY,
              lease_id INTEGER NOT NULL UNIQUE REFERENCES leases(id),
              client_id INTEGER NOT NULL REFERENCES clients(id),
              pool_id INTEGER NOT NULL REFERENCES pools(id),
              ip TEXT NOT NULL,
              orig_expire_at TEXT NOT NULL,
              mode TEXT NOT NULL CHECK(mode IN ('当拍释放','预约释意')),
              at TEXT NOT NULL
            );
            '''
        )
