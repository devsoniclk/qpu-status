"""Append snapshots to a CSV and compute uptime per backend from them."""
from __future__ import annotations
import csv, os
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List
from .adapters import Backend

FIELDS = ["time", "vendor", "name", "status", "qubits", "queue_seconds"]


def record(path: str, backends: List[Backend], when: str = "") -> None:
    when = when or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for b in backends:
            w.writerow({"time": when, "vendor": b.vendor, "name": b.name, "status": b.status,
                        "qubits": b.qubits, "queue_seconds": b.queue_seconds})


def uptime(path: str) -> Dict[str, Dict[str, float]]:
    """Per backend: share of snapshots online, share degraded, median queue (s). Retired backends excluded."""
    rows = defaultdict(list)
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            rows[f"{r['vendor']}/{r['name']}"].append(r)
    out = {}
    for k, rs in rows.items():
        if all(r["status"] == "retired" for r in rs):
            continue
        n = len(rs)
        qs = sorted(float(r["queue_seconds"]) for r in rs if r["queue_seconds"] not in ("", "None"))
        out[k] = {"snapshots": n, "online": sum(r["status"] == "online" for r in rs) / n,
                  "degraded": sum(r["status"] == "degraded" for r in rs) / n,
                  "median_queue_s": qs[len(qs) // 2] if qs else float("nan")}
    return out
