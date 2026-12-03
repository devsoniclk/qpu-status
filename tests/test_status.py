import json, os, tempfile, unittest
from qpu_status.adapters import Backend, fetch_json, normalise_ionq
from qpu_status.history import record, uptime

IONQ = [
    {"backend": "qpu.forte-1", "status": "available", "degraded": False, "qubits": 36, "average_queue_time": 90000, "last_updated": "t"},
    {"backend": "qpu.aria-1", "status": "available", "degraded": True, "qubits": 25, "average_queue_time": 0},
    {"backend": "qpu.harmony", "status": "retired", "qubits": 11},
    {"backend": "simulator", "status": "unavailable", "qubits": 29},
]


class T(unittest.TestCase):
    def test_normalise_ionq(self):
        b = {x.name: x for x in normalise_ionq(IONQ)}
        self.assertEqual(b["qpu.forte-1"].status, "online"); self.assertEqual(b["qpu.forte-1"].queue_seconds, 90.0)
        self.assertEqual(b["qpu.aria-1"].status, "degraded"); self.assertEqual(b["qpu.harmony"].status, "retired")
        self.assertEqual(b["simulator"].status, "offline"); self.assertIsNone(b["qpu.harmony"].queue_seconds)

    def test_history_uptime(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "h.csv")
            for i, st in enumerate(["online", "online", "offline", "degraded"]):
                record(p, [Backend("v", "a", st, 5, 10.0 * (i + 1)), Backend("v", "old", "retired")], when=f"t{i}")
            u = uptime(p)
            self.assertEqual(u["v/a"]["online"], 0.5); self.assertEqual(u["v/a"]["degraded"], 0.25)
            self.assertEqual(u["v/a"]["median_queue_s"], 30.0); self.assertNotIn("v/old", u)

    def test_json_adapter(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump([{"vendor": "lab", "name": "chip1", "status": "online", "qubits": 7}], fh)
        try:
            self.assertEqual(fetch_json(fh.name)[0].qubits, 7)
        finally:
            os.unlink(fh.name)


if __name__ == "__main__":
    unittest.main()
