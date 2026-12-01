#!/usr/bin/env python3
"""
Offline tests for manage_traces.py against an in-memory fake of the Opik REST API.

No network, no Opik account. The fake mirrors Opik 2.3.x behaviour for the calls the
script makes: GET /projects, GET /traces (page/size, filters on start_time and tags,
total), and POST /traces/delete (max 1,000 ids). Run:

    uv run python test_pagination_mock.py      # or: python -m unittest test_pagination_mock
"""

import io
import json
import os
import sys
import threading
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime, timedelta
from unittest import mock

import manage_traces as mt

NOW = datetime.now(tz=UTC)


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _parse(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)


class FakeResponse:
    def __init__(self, status: int, body: dict | None = None):
        self.status_code = status
        self._body = body or {}
        self.text = json.dumps(self._body)
        self.ok = status < 400

    def json(self):
        return self._body

    def raise_for_status(self):
        if not self.ok:
            raise mt.requests.HTTPError(f"{self.status_code}", response=self)


class FakeOpik:
    """In-memory Opik. visibility_lag = how many list reads a delete stays invisible for."""

    def __init__(self, visibility_lag: int = 0, never_visible: bool = False):
        self.project = {"id": "proj-1", "name": "my-project"}
        self.traces: dict[str, dict] = {}
        self.pending: dict[str, int] = {}  # id -> reads left before the delete is visible
        self.visibility_lag = visibility_lag
        self.never_visible = never_visible
        self.list_calls = 0
        self.delete_calls = 0
        self.max_delete_batch = 0
        self.truncate_seen = set()
        self.lock = threading.Lock()

    def add(self, n: int, days_ago: float, tags=None, prefix="t"):
        start = len(self.traces)
        for i in range(n):
            tid = f"{prefix}{start + i:06d}"
            self.traces[tid] = {
                "id": tid,
                "project_id": self.project["id"],
                "start_time": _iso(NOW - timedelta(days=days_ago, seconds=i)),
                "tags": list(tags or []),
            }

    def remaining(self, pred=lambda t: True) -> int:
        return sum(1 for t in self.traces.values() if pred(t))

    # --- request handlers --------------------------------------------------
    def get(self, url, headers=None, params=None, **_):
        params = params or {}
        if url.endswith("/projects"):
            return FakeResponse(200, {"content": [self.project], "total": 1, "page": 1})
        if url.endswith("/traces"):
            return self._list(params)
        return FakeResponse(404)

    def post(self, url, headers=None, json=None, **_):
        if url.endswith("/traces/delete"):
            ids = json["ids"]
            if not 1 <= len(ids) <= 1000:
                return FakeResponse(422, {"errors": ["ids size must be between 1 and 1000"]})
            self.delete_calls += 1
            self.max_delete_batch = max(self.max_delete_batch, len(ids))
            for tid in ids:
                if tid in self.traces:
                    if self.never_visible:
                        self.pending[tid] = 10**9
                    elif self.visibility_lag:
                        self.pending[tid] = self.visibility_lag
                    else:
                        del self.traces[tid]
            return FakeResponse(204)
        return FakeResponse(404)

    def _list(self, params):
        self.list_calls += 1
        if self.list_calls > 10_000:
            raise RuntimeError("fake server: runaway client (more than 10,000 list calls)")
        self.truncate_seen.add(params.get("truncate"))
        filters = json.loads(params.get("filters", "[]"))

        def match(t):
            for f in filters:
                v = f["value"]
                if f["field"] == "start_time":
                    st, cut = _parse(t["start_time"]), _parse(v)
                    if f["operator"] == "<" and not st < cut:
                        return False
                    if f["operator"] == ">" and not st > cut:
                        return False
                elif f["field"] == "tags":
                    if f["operator"] == "contains" and v not in t["tags"]:
                        return False
                    if f["operator"] == "not_contains" and v in t["tags"]:
                        return False
            return True

        rows = sorted((t for t in self.traces.values() if match(t)), key=lambda t: t["id"], reverse=True)
        page, size = int(params.get("page", 1)), int(params.get("size", 10))
        content = rows[(page - 1) * size : page * size]
        # Advance pending deletes: each read brings them one step closer to visible.
        for tid in list(self.pending):
            self.pending[tid] -= 1
            if self.pending[tid] <= 0:
                self.traces.pop(tid, None)
                del self.pending[tid]
        return FakeResponse(200, {"content": content, "total": len(rows), "page": page, "size": size})


def run_cli(fake: FakeOpik, *argv: str) -> str:
    out = io.StringIO()
    env = {"OPIK_API_KEY": "fake-key-for-tests", "OPIK_WORKSPACE": "my-workspace", "OPIK_BASE_URL": "http://fake"}
    with (
        mock.patch.dict(os.environ, env),
        mock.patch.object(mt.requests, "get", fake.get),
        mock.patch.object(mt.requests, "post", fake.post),
        mock.patch.object(mt.time, "sleep", lambda s: None),
        mock.patch.object(sys, "argv", ["manage_traces.py", *argv]),
        redirect_stdout(out),
    ):
        mt.main()
    return out.getvalue()


class TestManageTraces(unittest.TestCase):
    def test_delete_more_than_one_page(self):
        """The original bug: >1,000 matches looped forever. Must delete all old, keep recent."""
        fake = FakeOpik()
        fake.add(2500, days_ago=120)
        fake.add(300, days_ago=10, prefix="r")
        out = run_cli(fake, "delete", "--projects", "my-project", "--older-than-days", "90", "--yes")
        self.assertEqual(fake.remaining(), 300, out)
        self.assertTrue(all(t["id"].startswith("r") for t in fake.traces.values()))
        self.assertIn("Grand total: 2,500 traces deleted", out)
        self.assertLessEqual(fake.max_delete_batch, 1000)
        self.assertEqual(fake.truncate_seen - {None}, {"true"})

    def test_large_volume(self):
        fake = FakeOpik()
        fake.add(12_345, days_ago=200)
        fake.add(55, days_ago=1, prefix="r")
        out = run_cli(fake, "delete", "--older-than-days", "90", "--yes")
        self.assertEqual(fake.remaining(), 55)
        self.assertIn("Grand total: 12,345 traces deleted", out)

    def test_exact_page_boundary(self):
        fake = FakeOpik()
        fake.add(2000, days_ago=100)
        run_cli(fake, "delete", "--older-than-days", "90", "--yes")
        self.assertEqual(fake.remaining(), 0)

    def test_dry_run_counts_all_and_deletes_nothing(self):
        fake = FakeOpik()
        fake.add(2500, days_ago=120)
        fake.add(300, days_ago=10, prefix="r")
        out = run_cli(fake, "delete", "--older-than-days", "90", "--dry-run")
        self.assertEqual(fake.remaining(), 2800)
        self.assertEqual(fake.delete_calls, 0)
        self.assertIn("Grand total: 2,500 traces would be deleted", out)

    def test_list_count(self):
        fake = FakeOpik()
        fake.add(2500, days_ago=120)
        fake.add(300, days_ago=10, prefix="r")
        out = run_cli(fake, "list", "--older-than-days", "90")
        self.assertIn("Total: 2,500 traces", out)

    def test_delete_visible_after_a_lag(self):
        """Replica lag: deleted rows keep showing for a couple of reads. Must still finish."""
        fake = FakeOpik(visibility_lag=2)
        fake.add(3500, days_ago=120)
        out = run_cli(fake, "delete", "--older-than-days", "90", "--yes")
        self.assertEqual(fake.remaining(), 0, out)
        self.assertIn("Grand total: 3,500 traces deleted", out)

    def test_deletes_never_visible_stops_instead_of_looping(self):
        fake = FakeOpik(never_visible=True)
        fake.add(1500, days_ago=120)
        out = run_cli(fake, "delete", "--older-than-days", "90", "--yes")
        self.assertIn("still listed after being deleted", out)
        self.assertLess(fake.list_calls, 20)

    def test_ttl_rules_by_tag(self):
        fake = FakeOpik()
        fake.add(1200, days_ago=40, tags=["sensitive"], prefix="s")  # > 30d: delete
        fake.add(1100, days_ago=40, tags=["internal"], prefix="i")  # < 60d: keep
        fake.add(1300, days_ago=70, tags=["internal"], prefix="j")  # > 60d: delete
        fake.add(1050, days_ago=95, prefix="u")  # > 90d untagged: delete
        fake.add(400, days_ago=80, prefix="v")  # < 90d untagged: keep
        cfg = os.path.join(os.path.dirname(__file__), "_ttl_test.json")
        with open(cfg, "w") as f:
            json.dump(
                {
                    "ttl_rules": [
                        {"tags": ["sensitive", "PII"], "older_than_days": 30},
                        {"tags": ["internal"], "older_than_days": 60},
                        {"tags": [], "older_than_days": 90},
                    ]
                },
                f,
            )
        try:
            run_cli(fake, "delete", "--config", cfg, "--yes")
        finally:
            os.remove(cfg)
        left = {t["id"][0] for t in fake.traces.values()}
        self.assertEqual(left, {"i", "v"})
        self.assertEqual(fake.remaining(), 1500)

    def test_before_filters_on_start_time(self):
        """--before must use start_time, so traces backfilled with old start times still age out."""
        tf = mt.TraceFilter(before=NOW - timedelta(days=90))
        params = tf.to_api_params()
        self.assertNotIn("to_time", params)
        self.assertEqual(json.loads(params["filters"])[0]["field"], "start_time")
        self.assertEqual(json.loads(params["filters"])[0]["operator"], "<")


if __name__ == "__main__":
    unittest.main(verbosity=2)
