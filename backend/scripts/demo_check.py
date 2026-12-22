"""Pre-interview demo check: is the public LearnGraph AI demo ready right now?

Run it yourself shortly before showing the demo. It is a manual check, not a
keepalive: never schedule it. It needs no credentials and uses only the
standard library.

Requests: a few public GETs plus at most ONE live analysis POST (one of the ten
per-minute / 1,000 per-day demo quota slots). The POST is never retried
automatically. Only `/ready` is polled, and only with --wait-minutes.

    uv run --frozen python -m scripts.demo_check
    uv run --frozen python -m scripts.demo_check --wait-minutes 10   # after resuming Supabase
"""

import argparse
import json
import sys
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

WEB = "https://learngraph-ai-web.vercel.app"
API = "https://learngraph-ai-api.vercel.app"
RELEASE = "learngraph-full-v1"
PROFILE = "demo_base_cases"
SUPABASE_DASHBOARD = "https://supabase.com/dashboard/project/qnboukxsaczidpwtnadl"
PAGES = ("/", "/learn", "/class", "/examples", "/evaluation")
# Mira's canonical seed evidence (see readme "Try it in two minutes").
EXPECTED = {"base_cases": (0, 3), "function_calls": (3, 3)}
POLL_SECONDS = 15


@dataclass
class Response:
    status: int
    body: bytes
    headers: dict[str, str]
    ms: float

    def json(self) -> dict:
        """Parsed JSON object, or {} for non-JSON bodies (HTML error pages, network errors)."""
        try:
            value = json.loads(self.body)
        except ValueError:
            return {}
        return value if isinstance(value, dict) else {}


@dataclass
class Result:
    name: str
    state: str  # PASS, FAIL or SKIP
    detail: str
    ms: float | None = None


def http(
    method: str,
    url: str,
    body: dict | None = None,
    origin: str | None = None,
    timeout: float = 15.0,
) -> Response:
    """One HTTP exchange. Network errors become status 0; nothing is retried here."""
    headers = {"Accept": "application/json", "User-Agent": "learngraph-demo-check"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if origin:
        headers["Origin"] = origin
    started = time.perf_counter()
    try:
        with urlopen(Request(url, data=data, headers=headers, method=method), timeout=timeout) as r:
            payload, status, got = r.read(), r.status, dict(r.headers.items())
    except HTTPError as error:
        payload, status, got = error.read(), error.code, dict(error.headers.items())
    except (URLError, TimeoutError, OSError) as error:
        payload, status, got = str(error).encode(), 0, {}
    return Response(
        status,
        payload,
        {k.lower(): v for k, v in got.items()},
        (time.perf_counter() - started) * 1000,
    )


def code(response: Response) -> str:
    return str(response.json().get("code", ""))


def check(
    web: str,
    api: str,
    release: str,
    wait_minutes: float,
    analyze: bool,
    send=http,
    sleep=time.sleep,
    say=print,
) -> list[Result]:
    results: list[Result] = []

    for path in PAGES:
        r = send("GET", web + path)
        results.append(
            Result(f"web {path}", "PASS" if r.status == 200 else "FAIL", f"HTTP {r.status}", r.ms)
        )

    r = send("GET", api + "/health")
    healthy = r.status == 200 and r.json().get("status") == "ok"
    results.append(Result("api /health", "PASS" if healthy else "FAIL", f"HTTP {r.status}", r.ms))

    deadline = time.monotonic() + wait_minutes * 60
    r = send("GET", api + "/ready")
    while r.status != 200 and time.monotonic() < deadline:
        say(f"  ... /ready is HTTP {r.status}; waiting {POLL_SECONDS} s for the database")
        sleep(POLL_SECONDS)
        r = send("GET", api + "/ready")
    if r.status == 200:
        results.append(Result("api /ready (database)", "PASS", "HTTP 200", r.ms))
    else:
        if r.status == 0:
            hint = "API unreachable (network, DNS or deployment); the database was not tested"
        else:
            hint = (
                "database unavailable - Supabase Free pauses after about a week idle. "
                f"Resume it at {SUPABASE_DASHBOARD}, then rerun with --wait-minutes 10"
            )
        status = " ".join(filter(None, (f"HTTP {r.status}", code(r))))
        results.append(Result("api /ready (database)", "FAIL", f"{status}: {hint}", r.ms))
        results.append(Result("live analysis", "SKIP", "needs a ready database"))
        return results

    r = send("GET", api + "/api/v1/demo/release", origin=web)
    pointer = r.json().get("release_id") if r.status == 200 else None
    cors = r.headers.get("access-control-allow-origin") == web
    ok = r.status == 200 and pointer == release and cors
    results.append(
        Result(
            "release pointer + CORS",
            "PASS" if ok else "FAIL",
            f"HTTP {r.status}, release {pointer}, CORS for web origin "
            f"{'ok' if cors else 'missing'}",
            r.ms,
        )
    )
    if not ok:
        results.append(Result("live analysis", "SKIP", "release pointer check failed"))
        return results

    r = send("GET", f"{api}/api/v1/releases/{release}/profiles/{PROFILE}/seed", origin=web)
    if r.status != 200:
        results.append(Result("Mira seed", "FAIL", f"HTTP {r.status} {code(r)}", r.ms))
        results.append(Result("live analysis", "SKIP", "seed unavailable"))
        return results
    seed = r.json()
    if not {"versions", "profile", "activities"} <= seed.keys():
        results.append(Result("Mira seed", "FAIL", "unexpected response shape", r.ms))
        results.append(Result("live analysis", "SKIP", "seed unavailable"))
        return results
    results.append(Result("Mira seed", "PASS", f"{len(seed['activities'])} activities", r.ms))

    if not analyze:
        results.append(Result("live analysis", "SKIP", "--skip-analysis given"))
        return results
    request = {
        "contract_version": 1,
        "versions": seed["versions"],
        "profile_id": PROFILE,
        "sandbox_id": str(uuid4()),
        "local_revision": 0,
        "focus_concept_id": seed["profile"]["focus_concept_id"],
        "events": [],
    }
    r = send("POST", api + "/api/v1/demo/analyze", body=request, origin=web)
    if r.status == 429:
        wait = r.headers.get("retry-after", "?")
        results.append(
            Result(
                "live analysis",
                "FAIL",
                f"HTTP 429 quota: wait {wait} s before one manual rerun",
                r.ms,
            )
        )
        return results
    if r.status != 200:
        results.append(Result("live analysis", "FAIL", f"HTTP {r.status} {code(r)}", r.ms))
        return results
    bundle = r.json()
    if not {"estimates", "versions", "diagnosis"} <= bundle.keys():
        results.append(Result("live analysis", "FAIL", "unexpected response shape", r.ms))
        return results
    seen = {e["concept_id"]: (e["successes"], e["eligible_count"]) for e in bundle["estimates"]}
    problems = [f"{c} {seen.get(c)} != {v}" for c, v in EXPECTED.items() if seen.get(c) != v]
    if bundle["versions"] != seed["versions"]:
        problems.append("bundle versions differ from seed")
    if bundle["diagnosis"]["status"] != "supported_gap":
        problems.append(f"diagnosis {bundle['diagnosis']['status']}")
    results.append(
        Result(
            "live analysis",
            "FAIL" if problems else "PASS",
            "; ".join(problems)
            if problems
            else "Mira: base cases 0/3, function calls 3/3, supported gap",
            r.ms,
        )
    )
    return results


def report(results: list[Result], say=print) -> bool:
    for r in results:
        timing = f" ({r.ms:.0f} ms)" if r.ms is not None else ""
        say(f"[{r.state}] {r.name}{timing} - {r.detail}")
    failed = [r for r in results if r.state == "FAIL"]
    say("")
    say("READY FOR DEMO" if not failed else f"NOT READY: {len(failed)} problem(s) above")
    return not failed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--web", default=WEB, help="public web origin")
    parser.add_argument("--api", default=API, help="public API origin")
    parser.add_argument("--release", default=RELEASE, help="expected active analysis release")
    parser.add_argument(
        "--wait-minutes",
        type=float,
        default=0,
        help="poll /ready this long (e.g. 10 right after resuming Supabase)",
    )
    parser.add_argument(
        "--skip-analysis", action="store_true", help="do not send the one live analysis request"
    )
    args = parser.parse_args(argv)
    if not 0 <= args.wait_minutes <= 30:
        parser.error("--wait-minutes must be between 0 and 30")
    print(f"LearnGraph AI demo check - {args.web} / {args.api}")
    ok = report(
        check(
            args.web.rstrip("/"),
            args.api.rstrip("/"),
            args.release,
            args.wait_minutes,
            not args.skip_analysis,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
