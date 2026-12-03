from __future__ import annotations
import argparse, json, sys
from . import __version__
from .adapters import ADAPTERS, fetch_json
from .history import record, uptime

ICON = {"online": "UP", "degraded": "DEGRADED", "offline": "DOWN", "retired": "retired", "unknown": "?"}


def fmt_q(s):
    if s is None:
        return "-"
    return f"{s:.0f}s" if s < 120 else f"{s / 60:.0f}m" if s < 7200 else f"{s / 3600:.1f}h"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qpu-status", description="Status and queue times across quantum clouds.")
    ap.add_argument("--vendor", action="append", choices=sorted(ADAPTERS), help="limit to vendor(s)")
    ap.add_argument("--json-source", action="append", default=[], help="extra file/URL in qpu-status JSON shape")
    ap.add_argument("--all", action="store_true", help="include retired backends")
    ap.add_argument("--record", metavar="CSV", help="append this snapshot to a history CSV")
    ap.add_argument("--uptime", metavar="CSV", help="print uptime stats from a history CSV and exit")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    if a.uptime:
        u = uptime(a.uptime)
        if a.format == "json":
            print(json.dumps(u, indent=2)); return 0
        print(f"{'BACKEND':32} {'SNAPS':>5} {'ONLINE':>7} {'DEGR':>6} {'MED QUEUE':>9}")
        for k, v in sorted(u.items(), key=lambda kv: -kv[1]["online"]):
            print(f"{k:32} {v['snapshots']:5d} {v['online']:7.1%} {v['degraded']:6.1%} {fmt_q(v['median_queue_s'] if v['median_queue_s'] == v['median_queue_s'] else None):>9}")
        return 0
    backends, errors = [], []
    for name in (a.vendor or sorted(ADAPTERS)):
        try:
            backends += ADAPTERS[name]()
        except Exception as e:  # one vendor down must not hide the others
            errors.append(f"{name}: {e}")
    for src in a.json_source:
        try:
            backends += fetch_json(src)
        except Exception as e:
            errors.append(f"{src}: {e}")
    if a.record:
        record(a.record, backends)
    shown = [b for b in backends if a.all or b.status != "retired"]
    if a.format == "json":
        print(json.dumps({"backends": [b.as_dict() for b in shown], "errors": errors}, indent=2))
    else:
        print(f"{'VENDOR':8} {'BACKEND':28} {'STATUS':9} {'QUBITS':>6} {'QUEUE':>7}")
        for b in sorted(shown, key=lambda b: (b.status != "online", b.vendor, b.name)):
            print(f"{b.vendor:8} {b.name:28} {ICON.get(b.status, b.status):9} {str(b.qubits or '-'):>6} {fmt_q(b.queue_seconds):>7}")
        for e in errors:
            print(f"! could not reach {e}", file=sys.stderr)
    return 1 if errors and not backends else 0


if __name__ == "__main__":
    sys.exit(main())
