# -*- coding: utf-8 -*-
"""
Tier-0 Dual-Layer Cache Performance Benchmark.
Strictly respects MAX_LATENCY_PROBE_REQUESTS = 3 for live probe cap.
Exports clean UTF-8 Markdown report to ./output/performance_benchmark_report.md.
"""

from __future__ import annotations

from pathlib import Path
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from harness.cache import DualLayerCache, MAX_LATENCY_PROBE_REQUESTS
from harness.document import audit_document_formatting, export_markdown_document
from harness.prompt_router import LandingPagePromptRouter


def main() -> None:
    cache = DualLayerCache()
    router = LandingPagePromptRouter(cache=cache)

    sample_briefs = [
        ("Krono Audio", "สร้าง landing page หูฟังหรูหรา 3D exploded view obsidian"),
        ("Sora Botanicals", "สกินแคร์ธรรมชาติ ออร์แกนิก แนวสปา สงบ ผ่อนคลาย"),
        ("VectorMind Lab", "Clean white scientific AI research lab landing page with D3 graph"),
    ][:MAX_LATENCY_PROBE_REQUESTS]

    # 1. Cold generation & L2 write
    cold_times_ms = []
    for brand, brief in sample_briefs:
        t0 = time.perf_counter()
        router.synthesize_blueprint(brief=brief, brand_name=brand, export_to_output=False)
        cold_times_ms.append((time.perf_counter() - t0) * 1000.0)

    # 2. Warm L1 RAM hits
    l1_times_ms = []
    for brand, brief in sample_briefs:
        t0 = time.perf_counter()
        res = router.synthesize_blueprint(brief=brief, brand_name=brand, export_to_output=False)
        l1_times_ms.append((time.perf_counter() - t0) * 1000.0)
        assert res["cache_hit"] is True

    # 3. Clear L1 only -> measure L2 SQLite WAL + zlib hits
    cache.clear_l1()
    l2_times_ms = []
    for brand, brief in sample_briefs:
        t0 = time.perf_counter()
        res = router.synthesize_blueprint(brief=brief, brand_name=brand, export_to_output=False)
        l2_times_ms.append((time.perf_counter() - t0) * 1000.0)
        assert res["cache_hit"] is True

    stats = cache.get_stats()
    avg_cold = sum(cold_times_ms) / len(cold_times_ms)
    avg_l1 = sum(l1_times_ms) / len(l1_times_ms)
    avg_l2 = sum(l2_times_ms) / len(l2_times_ms)

    md_body = f"""## 1. Dual-Layer Cache Latency Summary

Probe count strictly capped at `{MAX_LATENCY_PROBE_REQUESTS}` (`MAX_LATENCY_PROBE_REQUESTS`).

| Layer | Avg Latency (ms) | Target SLA | Note |
| :--- | :--- | :--- | :--- |
| Cold Synthesis + L2 Write | {avg_cold:.3f} | N/A | First-time blueprint synthesis + SQLite WAL zlib write |
| L1 In-Memory LRU Hit | {avg_l1:.3f} | `< 1.0 ms` (target `< 0.2 ms`) | Thread-safe `OrderedDict` lookup |
| L2 SQLite WAL + zlib Hit | {avg_l2:.3f} | `< 5.0 ms` (target `< 2.0 ms`) | Decompresses level-6 BLOB & promotes to L1 |

---

## 2. Cache Telemetry Snapshot

| Metric | Value |
| :--- | :--- |
| `l1_hits` | {stats['l1_hits']} |
| `l2_hits` | {stats['l2_hits']} |
| `misses` | {stats['misses']} |
| `writes` | {stats['writes']} |
| `hit_ratio` | {stats['hit_ratio']} |
| `l1_items` | {stats['l1_items']} |
| `l2_entries` | {stats['l2_entries']} |
| `tokens_saved_est` | {stats['tokens_saved']} |
| `db_path` | `{stats['db_path']}` |

---

## 3. Caching Flow

```mermaid
flowchart LR
    Req["<b>Blueprint Request</b>"] --> L1["<b>L1 LRU RAM</b><br/>OrderedDict + RLock"]
    L1 -- "Miss" --> L2["<b>L2 SQLite WAL</b><br/>MMAP + zlib Level 6"]
    L2 -- "Miss" --> Gen["<b>Prompt Router Synthesis</b><br/>Store to L1 + L2"]
```
"""

    out_path = export_markdown_document(
        title="Landing-page-Master Cache Performance Benchmark",
        markdown_content=md_body,
        filename="performance_benchmark_report.md",
        include_pdf_guidance=False,
    )
    saved_audit = audit_document_formatting(out_path.read_text(encoding="utf-8"), check_clean_file_gate=True)

    print("Performance Benchmark Complete")
    print(f"  Avg Cold : {avg_cold:.3f} ms")
    print(f"  Avg L1   : {avg_l1:.3f} ms")
    print(f"  Avg L2   : {avg_l2:.3f} ms")
    print(f"  Hit Ratio: {stats['hit_ratio']} (L1={stats['l1_hits']}, L2={stats['l2_hits']}, Miss={stats['misses']})")
    print(f"  Report   : {out_path} (audit_passed={saved_audit['passed']})")

    if not saved_audit["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
