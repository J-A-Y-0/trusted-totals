"""Track request costs and enforce a caller-specified spending limit.

Before each request the caller reserves its worst case (input bound x the higher of the input and
cache-write rate, plus max output x the output rate). If the reservation does not fit under the
cap, SpendLimitReached is raised and the run stops. After the request the reservation is settled
with the billed cost. A reservation that was never settled (crash) keeps counting at its full
reserved amount, so the cap holds across crashes and concurrent runs (fcntl lock on the file).
"""
import fcntl
import json
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
COST_FILE = HERE / "_local" / "request_costs.json"


class SpendLimitReached(Exception):
    pass


def usd(nano):
    return "none" if nano is None else f"${nano / 1e9:.4f}"


class RequestCosts:
    def __init__(self, path=COST_FILE, cap_nano=None):
        self.path = Path(path)
        self.cap = None if cap_nano is None else int(cap_nano)
        self._thread_lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked() as data:
            if data["cap_nano_usd"] != self.cap:
                raise ValueError(f"{self.path} has cap {usd(data['cap_nano_usd'])}, not {usd(self.cap)}")

    @contextmanager
    def _locked(self):
        with self._thread_lock:
            lock = open(str(self.path) + ".lock", "a+")
            try:
                fcntl.flock(lock, fcntl.LOCK_EX)
                data = (json.loads(self.path.read_text()) if self.path.exists()
                        else {"cap_nano_usd": self.cap, "entries": []})
                yield data
                tmp = self.path.with_suffix(".tmp")
                tmp.write_text(json.dumps(data, indent=0))
                os.replace(tmp, self.path)
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)
                lock.close()

    @staticmethod
    def _committed(data):
        return sum(e["settled"] if e["settled"] is not None else e["reserved"] for e in data["entries"])

    def reserve(self, run, model, request_key, worst_nano):
        """Return an entry id, or raise SpendLimitReached if the worst case would pass the cap."""
        with self._locked() as data:
            committed = self._committed(data)
            if self.cap is not None and committed + worst_nano > self.cap:
                raise SpendLimitReached(f"next request needs up to {usd(worst_nano)}; committed {usd(committed)} "
                                      f"of cap {usd(self.cap)}")
            entry = {"id": len(data["entries"]) + 1, "run": run, "model": model, "request": request_key,
                     "reserved": int(worst_nano), "settled": None, "at": time.time()}
            data["entries"].append(entry)
            return entry["id"]

    def settle(self, entry_id, cost_nano):
        with self._locked() as data:
            entry = data["entries"][entry_id - 1]
            if entry["settled"] is not None:
                raise ValueError(f"request_costs entry {entry_id} already settled")
            entry["settled"] = int(cost_nano)

    def totals(self):
        with self._locked() as data:
            settled = sum(e["settled"] for e in data["entries"] if e["settled"] is not None)
            open_ = sum(e["reserved"] for e in data["entries"] if e["settled"] is None)
            return {"settled_nano_usd": settled, "open_reserved_nano_usd": open_, "cap_nano_usd": self.cap,
                    "requests": len(data["entries"])}

    def summary(self):
        t = self.totals()
        return (f"spend so far {usd(t['settled_nano_usd'])} settled + {usd(t['open_reserved_nano_usd'])} "
                f"unsettled, cap {usd(t['cap_nano_usd'])}, {t['requests']} requests")
