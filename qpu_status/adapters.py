"""Vendor adapters. Each returns a list of Backend records in one common shape.

Only adapters verified against a live public API ship here. To add a vendor,
write a function `fetch() -> list[Backend]` and register it in ADAPTERS, or
point the `json` adapter at any URL/file that returns the common shape."""
from __future__ import annotations
import json, urllib.request
from dataclasses import asdict, dataclass
from typing import Callable, Dict, List, Optional

UA = {"User-Agent": "qpu-status", "Accept": "application/json"}


@dataclass
class Backend:
    vendor: str
    name: str
    status: str                  # online | degraded | offline | retired | unknown
    qubits: Optional[int] = None
    queue_seconds: Optional[float] = None
    updated: str = ""

    def as_dict(self):
        return asdict(self)


def _get(url: str, timeout: float = 20.0):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return json.loads(r.read())


IONQ_URL = "https://api.ionq.co/v0.4/backends"


def normalise_ionq(rows) -> List[Backend]:
    out = []
    for r in rows:
        st = str(r.get("status", "unknown")).lower()
        if r.get("degraded") and st in ("available", "online"):
            st = "degraded"
        st = {"available": "online", "unavailable": "offline", "calibrating": "degraded"}.get(st, st)
        q = r.get("average_queue_time")
        out.append(Backend("ionq", r.get("backend", "?"), st, r.get("qubits"),
                           (q / 1000.0) if isinstance(q, (int, float)) else None, r.get("last_updated", "")))
    return out


def fetch_ionq() -> List[Backend]:
    return normalise_ionq(_get(IONQ_URL))


def fetch_json(source: str) -> List[Backend]:
    data = _get(source) if source.startswith(("http://", "https://")) else json.load(open(source))
    return [Backend(**{k: r.get(k) for k in Backend.__dataclass_fields__}) for r in data]


ADAPTERS: Dict[str, Callable[[], List[Backend]]] = {"ionq": fetch_ionq}
