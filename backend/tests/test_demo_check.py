"""Offline tests for the pre-interview demo check; no network access."""

import json

import pytest

from scripts import demo_check
from scripts.demo_check import Response, check, report

WEB, API = "https://web.test", "https://api.test"
VERSIONS = {"release_id": "learngraph-full-v1", "release_hash": "a" * 64}


def ok(payload=None, status=200, headers=None):
    return Response(status, json.dumps(payload or {}).encode(), headers or {}, 5.0)


def bundle(base=(0, 3), calls=(3, 3), status="supported_gap", versions=VERSIONS):
    estimates = [
        {"concept_id": "base_cases", "successes": base[0], "eligible_count": base[1]},
        {"concept_id": "function_calls", "successes": calls[0], "eligible_count": calls[1]},
    ]
    return {"estimates": estimates, "versions": versions, "diagnosis": {"status": status}}


class Fake:
    """Routes (method, path) to a response, or to a list consumed one per call."""

    def __init__(self, **overrides):
        self.calls = []
        self.routes = {
            ("GET", "/health"): ok({"status": "ok"}),
            ("GET", "/ready"): ok({"status": "ready"}),
            ("GET", "/api/v1/demo/release"): ok(
                {"release_id": "learngraph-full-v1"}, headers={"access-control-allow-origin": WEB}
            ),
            ("GET", "/api/v1/releases/learngraph-full-v1/profiles/demo_base_cases/seed"): ok(
                {
                    "versions": VERSIONS,
                    "profile": {"focus_concept_id": "base_cases"},
                    "activities": [{}] * 84,
                }
            ),
            ("POST", "/api/v1/demo/analyze"): ok(bundle()),
        }
        self.routes.update(overrides)

    def __call__(self, method, url, body=None, origin=None, timeout=15.0):
        path = url.removeprefix(API).removeprefix(WEB) or "/"
        self.calls.append((method, path, body, origin))
        if method == "GET" and url.startswith(WEB):
            return ok(status=200)
        route = self.routes[(method, path)]
        return route.pop(0) if isinstance(route, list) else route

    def posts(self):
        return [c for c in self.calls if c[0] == "POST"]


def run(fake, wait=0, analyze=True, sleeps=None):
    lines = []
    results = check(
        WEB,
        API,
        "learngraph-full-v1",
        wait,
        analyze,
        send=fake,
        sleep=lambda s: (sleeps if sleeps is not None else []).append(s),
        say=lines.append,
    )
    return {r.name: r for r in results}, results


def test_healthy_demo_passes_with_exactly_one_browser_like_analysis():
    fake = Fake()
    by_name, results = run(fake)
    assert all(r.state == "PASS" for r in results), results
    assert {f"web {p}" for p in demo_check.PAGES} <= by_name.keys()
    [(_, _, body, origin)] = fake.posts()
    assert origin == WEB and body["events"] == [] and body["local_revision"] == 0
    assert body["versions"] == VERSIONS and body["focus_concept_id"] == "base_cases"
    assert report(results, say=lambda _: None) is True


def test_paused_database_fails_with_resume_hint_and_sends_no_analysis():
    paused = ok({"code": "dependency_unavailable"}, status=503)
    fake = Fake()
    fake.routes[("GET", "/ready")] = paused
    by_name, results = run(fake)
    assert by_name["api /ready (database)"].state == "FAIL"
    assert by_name["api /ready (database)"].detail.startswith("HTTP 503 dependency_unavailable: ")
    assert demo_check.SUPABASE_DASHBOARD in by_name["api /ready (database)"].detail
    assert by_name["live analysis"].state == "SKIP"
    assert fake.posts() == []
    assert report(results, say=lambda _: None) is False


def test_waiting_polls_only_ready_until_the_resumed_database_answers():
    paused = ok({"code": "dependency_unavailable"}, status=503)
    fake = Fake()
    fake.routes[("GET", "/ready")] = [paused, paused, ok({"status": "ready"})]
    sleeps = []
    by_name, _ = run(fake, wait=5, sleeps=sleeps)
    assert by_name["api /ready (database)"].state == "PASS"
    assert sleeps == [demo_check.POLL_SECONDS] * 2
    assert len(fake.posts()) == 1


def test_quota_exhaustion_is_reported_and_never_retried():
    fake = Fake()
    fake.routes[("POST", "/api/v1/demo/analyze")] = ok(
        {"code": "quota_exhausted"}, status=429, headers={"retry-after": "42"}
    )
    by_name, _ = run(fake)
    assert by_name["live analysis"].state == "FAIL"
    assert "wait 42 s" in by_name["live analysis"].detail
    assert len(fake.posts()) == 1


def test_skip_analysis_sends_no_post():
    fake = Fake()
    by_name, _ = run(fake, analyze=False)
    assert by_name["live analysis"].state == "SKIP" and fake.posts() == []


def test_network_failure_and_html_bodies_fail_cleanly():
    down = Response(0, b"<urlopen error timed out>", {}, 3000.0)
    fake = Fake()
    fake.routes[("GET", "/health")] = down
    fake.routes[("GET", "/ready")] = Response(503, b"<html>gateway</html>", {}, 9.0)
    by_name, _ = run(fake)
    assert by_name["api /health"].state == "FAIL"
    ready = by_name["api /ready (database)"]
    assert ready.state == "FAIL" and demo_check.SUPABASE_DASHBOARD in ready.detail

    fake = Fake()
    fake.routes[("GET", "/ready")] = down
    ready = run(fake)[0]["api /ready (database)"]
    assert ready.detail.startswith("HTTP 0: API unreachable")
    assert demo_check.SUPABASE_DASHBOARD not in ready.detail


def test_unexpected_evidence_versions_or_cors_are_named():
    fake = Fake()
    fake.routes[("POST", "/api/v1/demo/analyze")] = ok(
        bundle(base=(1, 3), status="ambiguous", versions={"release_id": "other"})
    )
    by_name, _ = run(fake)
    detail = by_name["live analysis"].detail
    assert "base_cases (1, 3) != (0, 3)" in detail
    assert "versions differ" in detail and "diagnosis ambiguous" in detail

    fake = Fake()
    fake.routes[("GET", "/api/v1/demo/release")] = ok({"release_id": "learngraph-full-v1"})
    by_name, _ = run(fake)
    assert by_name["release pointer + CORS"].state == "FAIL"
    assert "CORS for web origin missing" in by_name["release pointer + CORS"].detail
    assert fake.posts() == []


def test_main_rejects_long_waits():
    with pytest.raises(SystemExit):
        demo_check.main(["--wait-minutes", "31"])
