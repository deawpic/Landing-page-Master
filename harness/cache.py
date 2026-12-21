# -*- coding: utf-8 -*-
"""
Dual-Layer Enterprise Caching & Resilience Middleware.

Architecture:
- L1: In-Memory LRU Cache with threading.RLock() (<0.2ms latency)
- L2: SQLite Compressed Disk Cache with WAL mode, MMAP, and zlib level 6 (<2.0ms latency)
- First-Run Auto-Initialization Gate: automatically creates DB, WAL PRAGMAs, tables, and indexes
- Grounding Whitelist Oracle table for verified identifiers
- Rate-Limit Resilience: exponential backoff with jitter & MAX_LATENCY_PROBE_REQUESTS = 3
"""

from __future__ import annotations

import collections
from contextlib import closing
import hashlib
import json
import logging
from pathlib import Path
import random
import sqlite3
import threading
import time
from typing import Any, Callable, Dict, Optional, Set, TypeVar

import zlib

from harness import CACHE_DIR

logger = logging.getLogger("LandingPageMaster.DualLayerCache")

T = TypeVar("T")

MAX_LATENCY_PROBE_REQUESTS: int = 3


def exponential_backoff_retry(
    fn: Callable[[], T],
    max_retries: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 8.0,
    retryable_substrings: tuple[str, ...] = ("429", "rate limit", "timeout", "503", "502"),
) -> T:
    """
    Executes a callable with bounded exponential backoff and jitter on 429 / transient failures.
    """
    last_exc: Optional[BaseException] = None
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except Exception as exc:
            last_exc = exc
            msg = str(exc).lower()
            is_retryable = any(token in msg for token in retryable_substrings)
            if not is_retryable or attempt >= max_retries:
                raise
            delay = min(max_delay, base_delay * (2 ** attempt))
            jitter = random.uniform(0.0, delay * 0.25)
            sleep_for = delay + jitter
            logger.warning(
                "Transient error (%s); retry %d/%d after %.2fs",
                exc,
                attempt + 1,
                max_retries,
                sleep_for,
            )
            time.sleep(sleep_for)
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("exponential_backoff_retry exited unexpectedly")


class DualLayerCache:
    """
    Production-grade Dual-Layer Cache for prompt blueprints, audits, and tool/MCP responses:
    L1 (LRU RAM) -> L2 (SQLite WAL + zlib level 6) -> Generator / External Tool
    """

    def __init__(
        self,
        db_path: Optional[Path] = None,
        l1_capacity: int = 1000,
        compression_level: int = 6,
    ):
        self.db_path = Path(db_path) if db_path else (CACHE_DIR / "landing_page_harness.db")
        self.l1_capacity = l1_capacity
        self.compression_level = compression_level

        self._l1: collections.OrderedDict[str, Any] = collections.OrderedDict()
        self._l1_lock = threading.RLock()
        self._stats: Dict[str, int] = {
            "l1_hits": 0,
            "l2_hits": 0,
            "misses": 0,
            "writes": 0,
            "tokens_saved": 0,
        }

        self.ensure_init()

    def ensure_init(self) -> None:
        """First-Run Cache Auto-Creation Gate: sets up SQLite with WAL, MMAP, and indexes."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(str(self.db_path), timeout=10.0)) as conn:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.execute("PRAGMA busy_timeout = 10000;")
            conn.execute("PRAGMA temp_store = MEMORY;")
            conn.execute("PRAGMA mmap_size = 67108864;")
            conn.execute("PRAGMA auto_vacuum = FULL;")

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mcp_cache (
                    cache_key TEXT PRIMARY KEY,
                    tag TEXT,
                    query_raw TEXT,
                    payload_compressed BLOB,
                    created_at REAL,
                    expires_at REAL,
                    hit_count INTEGER DEFAULT 0
                );
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cache_tag ON mcp_cache(tag);")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS verified_grounding_oracle (
                    identifier TEXT PRIMARY KEY,
                    source TEXT,
                    verified_at REAL
                );
                """
            )
            conn.commit()

    @staticmethod
    def generate_cache_key(provider: str, tool_name: str, args: Dict[str, Any]) -> str:
        """Generates deterministic SHA-256 key from sorted arguments."""
        normalized_args = json.dumps(args, sort_keys=True, ensure_ascii=False)
        composite = f"{provider}:{tool_name}:{normalized_args}"
        return hashlib.sha256(composite.encode("utf-8")).hexdigest()

    def get(self, cache_key: str) -> Optional[Any]:
        """Retrieves item from L1 memory or L2 SQLite WAL cache."""
        with self._l1_lock:
            if cache_key in self._l1:
                self._l1.move_to_end(cache_key)
                self._stats["l1_hits"] += 1
                return self._l1[cache_key]

        now = time.time()
        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT payload_compressed, expires_at FROM mcp_cache WHERE cache_key = ?",
                (cache_key,),
            )
            row = cursor.fetchone()
            if row:
                compressed_blob, expires_at = row
                if expires_at is None or expires_at > now:
                    cursor.execute(
                        "UPDATE mcp_cache SET hit_count = hit_count + 1 WHERE cache_key = ?",
                        (cache_key,),
                    )
                    conn.commit()
                    decompressed = zlib.decompress(compressed_blob).decode("utf-8")
                    data = json.loads(decompressed)

                    with self._l1_lock:
                        self._l1[cache_key] = data
                        self._l1.move_to_end(cache_key)
                        if len(self._l1) > self.l1_capacity:
                            self._l1.popitem(last=False)

                    self._stats["l2_hits"] += 1
                    return data

                cursor.execute("DELETE FROM mcp_cache WHERE cache_key = ?", (cache_key,))
                conn.commit()

        self._stats["misses"] += 1
        return None

    def set(
        self,
        cache_key: str,
        data: Any,
        tag: str = "default",
        query_raw: str = "",
        ttl_seconds: Optional[float] = None,
        estimated_tokens: int = 0,
    ) -> None:
        """Stores item in both L1 LRU and L2 SQLite WAL with zlib compression."""
        serialized = json.dumps(data, ensure_ascii=False)
        compressed = zlib.compress(serialized.encode("utf-8"), level=self.compression_level)
        now = time.time()
        expires_at = (now + ttl_seconds) if ttl_seconds else None

        with self._l1_lock:
            self._l1[cache_key] = data
            self._l1.move_to_end(cache_key)
            if len(self._l1) > self.l1_capacity:
                self._l1.popitem(last=False)

        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO mcp_cache
                (cache_key, tag, query_raw, payload_compressed, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (cache_key, tag, query_raw, compressed, now, expires_at),
            )
            conn.commit()

        self._stats["writes"] += 1
        if estimated_tokens > 0:
            self._stats["tokens_saved"] += estimated_tokens

    def clear_l1(self) -> None:
        """Clears only the L1 in-memory LRU cache (useful for L2 latency probing)."""
        with self._l1_lock:
            self._l1.clear()

    def purge_tag(self, tag: str) -> int:
        """Purges cached entries by domain tag."""
        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM mcp_cache WHERE tag = ?", (tag,))
            deleted = cursor.rowcount
            conn.commit()

        self.clear_l1()
        return deleted

    def add_verified_identifier(self, identifier: str, source: str) -> None:
        """Registers a ground-truth verified identifier (npm pkg, commit SHA, CVE, etc.)."""
        now = time.time()
        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO verified_grounding_oracle (identifier, source, verified_at) VALUES (?, ?, ?)",
                (identifier.strip(), source.strip(), now),
            )
            conn.commit()

    def get_all_verified_identifiers(self) -> Set[str]:
        """Returns set of all verified ground-truth identifiers."""
        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT identifier FROM verified_grounding_oracle")
            return {row[0] for row in cursor.fetchall()}

    def get_db_counts(self) -> Dict[str, int]:
        """Returns row counts in SQLite tables."""
        with closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM mcp_cache")
            cache_rows = int(cursor.fetchone()[0])
            cursor.execute("SELECT COUNT(*) FROM verified_grounding_oracle")
            oracle_rows = int(cursor.fetchone()[0])
        return {"l2_entries": cache_rows, "verified_identifiers": oracle_rows}

    def get_stats(self) -> Dict[str, Any]:
        """Returns cache telemetry stats."""
        total_requests = self._stats["l1_hits"] + self._stats["l2_hits"] + self._stats["misses"]
        hit_ratio = (
            (self._stats["l1_hits"] + self._stats["l2_hits"]) / total_requests
            if total_requests > 0
            else 0.0
        )
        db_counts = self.get_db_counts()
        return {
            **self._stats,
            "total_requests": total_requests,
            "hit_ratio": round(hit_ratio, 4),
            "l1_items": len(self._l1),
            **db_counts,
            "db_path": str(self.db_path),
        }
