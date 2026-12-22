"""Real 300-VU x 60-second async baseline/load tester for the RechargeMe FastAPI backend.

Runs against internal RechargeMe endpoints (never hammers external third-party APIs).
Outputs exact RPS, Min/Avg/P50/P95/P99/Max latencies, error rate, per-endpoint stats,
and 5-second time-series buckets to JSON.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import httpx

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = REPO_ROOT / "testing" / "reports" / "load_test_results.json"

ENDPOINTS = [
    ("GET /api/health", "/api/health", 0.35),
    ("GET /api/chargers/nearby (Bengaluru 5km)", "/api/chargers/nearby?lat=12.9716&lng=77.5946&radius_km=5&status=available", 0.30),
    ("GET /api/chargers/nearby (All Areas)", "/api/chargers/nearby?lat=13.0895&lng=80.2739&all_locations=true&status=available", 0.25),
    ("GET /openapi.json", "/openapi.json", 0.10),
]


def _pick_endpoint(seq: int) -> tuple[str, str]:
    # Deterministic weighted round-robin
    slot = (seq % 20) / 20.0
    acc = 0.0
    for name, path, weight in ENDPOINTS:
        acc += weight
        if slot < acc:
            return name, path
    return ENDPOINTS[0][0], ENDPOINTS[0][1]


def _percentile(sorted_vals: List[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, int(math.ceil((pct / 100.0) * len(sorted_vals))) - 1))
    return round(sorted_vals[idx], 2)


def _summarize(latencies: List[float]) -> Dict[str, float]:
    if not latencies:
        return {"min_ms": 0.0, "avg_ms": 0.0, "p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0, "max_ms": 0.0}
    s = sorted(latencies)
    return {
        "min_ms": round(s[0], 2),
        "avg_ms": round(sum(s) / len(s), 2),
        "p50_ms": _percentile(s, 50),
        "p95_ms": _percentile(s, 95),
        "p99_ms": _percentile(s, 99),
        "max_ms": round(s[-1], 2),
    }


async def run_load_test(base_url: str, vus: int, duration_sec: int, think_ms: int) -> Dict[str, Any]:
    base_url = base_url.rstrip("/")
    limits = httpx.Limits(max_connections=vus + 50, max_keepalive_connections=vus + 20)
    timeout = httpx.Timeout(10.0, connect=5.0)

    all_latencies: List[float] = []
    per_endpoint: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"requests": 0, "ok": 0, "errors": 0, "status_codes": defaultdict(int), "latencies": []}
    )
    buckets: Dict[int, Dict[str, Any]] = defaultdict(lambda: {"requests": 0, "ok": 0, "errors": 0, "latencies": []})

    total_ok = 0
    total_err = 0
    seq_counter = 0
    lock = asyncio.Lock()

    start_wall = time.monotonic()
    deadline = start_wall + duration_sec

    async with httpx.AsyncClient(base_url=base_url, limits=limits, timeout=timeout) as client:
        # Warm up 1 request so TCP/TLS/app pools are ready
        try:
            await client.get("/api/health")
        except Exception:
            pass

        async def worker(worker_id: int) -> None:
            nonlocal total_ok, total_err, seq_counter
            # Small stagger over first 1.5s to avoid artificial simultaneous SYN storm
            await asyncio.sleep((worker_id % 60) * 0.025)
            local_seq = worker_id
            while time.monotonic() < deadline:
                local_seq += vus
                ep_name, ep_path = _pick_endpoint(local_seq)
                t0 = time.monotonic()
                ok = False
                code_str = "ERR"
                try:
                    resp = await client.get(ep_path)
                    code_str = str(resp.status_code)
                    ok = 200 <= resp.status_code < 400
                except Exception as exc:
                    code_str = type(exc).__name__
                ms = (time.monotonic() - t0) * 1000.0
                bucket_idx = int((time.monotonic() - start_wall) // 5) * 5
                if bucket_idx >= duration_sec:
                    bucket_idx = max(0, duration_sec - 5)

                async with lock:
                    seq_counter += 1
                    all_latencies.append(ms)
                    ep = per_endpoint[ep_name]
                    ep["requests"] += 1
                    ep["status_codes"][code_str] += 1
                    ep["latencies"].append(ms)
                    b = buckets[bucket_idx]
                    b["requests"] += 1
                    b["latencies"].append(ms)
                    if ok:
                        total_ok += 1
                        ep["ok"] += 1
                        b["ok"] += 1
                    else:
                        total_err += 1
                        ep["errors"] += 1
                        b["errors"] += 1

                if think_ms > 0:
                    await asyncio.sleep(think_ms / 1000.0)

        await asyncio.gather(*(worker(i) for i in range(vus)))

    elapsed = max(0.001, time.monotonic() - start_wall)
    total_reqs = len(all_latencies)
    rps = round(total_reqs / elapsed, 2)
    err_rate = round((total_err / total_reqs) * 100.0, 2) if total_reqs else 0.0
    stats = _summarize(all_latencies)

    endpoint_report = []
    for name, _, _ in ENDPOINTS:
        ep = per_endpoint.get(name)
        if not ep:
            continue
        es = _summarize(ep["latencies"])
        endpoint_report.append(
            {
                "endpoint": name,
                "requests": ep["requests"],
                "ok": ep["ok"],
                "errors": ep["errors"],
                "rps": round(ep["requests"] / elapsed, 2),
                "error_rate_pct": round((ep["errors"] / ep["requests"]) * 100.0, 2) if ep["requests"] else 0.0,
                "status_codes": dict(ep["status_codes"]),
                **es,
            }
        )

    timeseries = []
    for sec in sorted(buckets.keys()):
        b = buckets[sec]
        bs = _summarize(b["latencies"])
        timeseries.append(
            {
                "window": f"{sec}s–{sec+5}s",
                "start_sec": sec,
                "requests": b["requests"],
                "rps": round(b["requests"] / 5.0, 2),
                "ok": b["ok"],
                "errors": b["errors"],
                "avg_ms": bs["avg_ms"],
                "p95_ms": bs["p95_ms"],
            }
        )

    result = {
        "target_url": base_url,
        "virtual_users": vus,
        "duration_target_sec": duration_sec,
        "duration_actual_sec": round(elapsed, 2),
        "think_time_ms": think_ms,
        "total_requests": total_reqs,
        "successful_requests": total_ok,
        "failed_requests": total_err,
        "error_rate_pct": err_rate,
        "requests_per_second": rps,
        "latency": stats,
        "endpoints": endpoint_report,
        "timeseries_5s": timeseries,
        "executed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"=== LOAD TEST COMPLETE ({vus} VUs x {elapsed:.1f}s) ===")
    print(f"Total Requests : {total_reqs} ({total_ok} OK, {total_err} Failed, {err_rate}% error)")
    print(f"Throughput     : {rps} req/sec")
    print(f"Latency (ms)   : Min={stats['min_ms']} | Avg={stats['avg_ms']} | P50={stats['p50_ms']} | P95={stats['p95_ms']} | P99={stats['p99_ms']} | Max={stats['max_ms']}")
    print(f"Saved          : {OUT_PATH}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="RechargeMe Baseline/Load Tester")
    parser.add_argument("--target", default="http://127.0.0.1:8000")
    parser.add_argument("--vus", type=int, default=300)
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--think-ms", type=int, default=1000, help="Think time between requests per VU (ms)")
    args = parser.parse_args()
    asyncio.run(run_load_test(args.target, args.vus, args.duration, args.think_ms))


if __name__ == "__main__":
    main()
