"""Benchmark: N trivial jobs through ScoreRunner vs. a bare process pool.

    python pasc/tests/bench_runner.py [N] [WORKERS]

Reports throughput and how much of the wall time is checkpointing (segment
writes incl. fsync) and finalisation (sorted output write).
"""
from __future__ import annotations

import concurrent.futures as cf
import os
import sys
import tempfile
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(_HERE.parent / "lib"), str(_HERE)]

import jobfuncs  # noqa: E402
import runner  # noqa: E402


def bare_pool(jobs, workers: int, chunk: int) -> float:
    """Same work, same chunking, no key encoding, no store: the IPC floor."""
    t0 = time.perf_counter()
    with cf.ProcessPoolExecutor(workers) as ex:
        n = sum(1 for _ in ex.map(jobfuncs.trivial, jobs, chunksize=chunk))
    assert n == len(jobs)
    return time.perf_counter() - t0


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else (os.cpu_count() or 1)
    jobs = [(i // 100, i % 100) for i in range(n)]
    print(f"jobs={n:,} workers={workers} cpu_count={os.cpu_count()} pyarrow={runner.HAVE_PYARROW}")

    bare = min(bare_pool(jobs, workers, 1000) for _ in range(3))
    print(f"{'bare ProcessPoolExecutor.map (chunk 1000)':<46} {bare:6.2f}s {n / bare:>10,.0f} jobs/s")

    # (format, fsync, flush_every, chunk_size); the last row of each format
    # forces ~100 small segments to show the cost of very frequent checkpoints
    configs = [("tsv.gz", True, 20000, None), ("tsv.gz", False, 20000, None), ("tsv.gz", True, 1000, 500)]
    if runner.HAVE_PYARROW:
        configs = [("parquet", True, 20000, None), ("parquet", False, 20000, None),
                   ("parquet", True, 1000, 500)] + configs
    hdr = f"{'ScoreRunner config':<46} {'wall':>7} {'jobs/s':>10} {'ckpt':>7} {'ckpt%':>6} {'segs':>5} {'final':>6} {'resume':>7}"
    print(hdr)
    for fmt, fsync, flush_every, chunk in configs:
        best = None
        for _ in range(3):
            with tempfile.TemporaryDirectory(dir=os.environ.get("BENCH_DIR")) as d:
                out = Path(d) / ("o.parquet" if fmt == "parquet" else "o.tsv.gz")
                kw = dict(fmt=fmt, workers=workers, fsync=fsync, flush_every=flush_every, chunk_size=chunk, progress=False)
                s = runner.ScoreRunner(jobfuncs.trivial, out, **kw).run(jobs)
                assert s.ran_ok == n and s.records == n
                t0 = time.perf_counter()
                s2 = runner.ScoreRunner(jobfuncs.trivial, out, **kw).run(jobs)
                resume = time.perf_counter() - t0
                assert s2.skipped_ok == n and s2.ran_ok == 0
                size = out.stat().st_size
            if best is None or s.elapsed_s < best[0].elapsed_s:
                best = (s, resume, size)
        s, resume, size = best
        label = f"{fmt} fsync={fsync} flush_every={flush_every} chunk={chunk or 'auto'}"
        print(f"{label:<46} {s.elapsed_s:6.2f}s {n / s.elapsed_s:>10,.0f} {s.checkpoint_s:6.3f}s "
              f"{100 * s.checkpoint_s / s.elapsed_s:5.1f}% {s.n_segments:>5} {s.finalize_s:5.2f}s {resume:6.2f}s"
              f"   ({size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
