# qpu-status

**One status page for quantum clouds, with uptime history.**

```bash
pip install git+https://github.com/devsoniclk/qpu-status
qpu-status                          # live table: status, qubits, queue time
qpu-status --record history.csv     # append a snapshot (run on a cron)
qpu-status --uptime history.csv     # online %, degraded %, median queue per backend
```

Ships with an adapter for IonQ's public backends API, verified live. Other providers can be added through `--json-source FILE_OR_URL` in this shape:

```json
[{"vendor": "lab", "name": "chip1", "status": "online", "qubits": 7, "queue_seconds": 30}]
```

Adapters for providers that need an account token are welcome as pull requests; each one must be checked against the real API before it is merged. MIT licensed, no dependencies.
