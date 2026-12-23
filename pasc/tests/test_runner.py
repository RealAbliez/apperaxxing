"""Tests for runner.ScoreRunner (both store formats where pyarrow is present)."""
from __future__ import annotations

import gzip
import io
import itertools
import os
import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

import jobfuncs
import runner
from runner import Record, RunnerError, ScoreRunner, StoreCorruptError, read_results

FORMATS = ["tsv.gz"] + (["parquet"] if runner.HAVE_PYARROW else [])
SUFFIX = {"tsv.gz": ".tsv.gz", "parquet": ".parquet"}


@pytest.fixture(params=FORMATS)
def fmt(request):
    return request.param


def out_path(tmp_path: Path, fmt: str) -> Path:
    return tmp_path / f"scores{SUFFIX[fmt]}"


def jobs_grid(n: int, m: int):
    return [(i, j) for i in range(n) for j in range(m)]


def make(func, path, **kw):
    kw.setdefault("progress", False)
    kw.setdefault("workers", 2)
    return ScoreRunner(func, path, **kw)


# ----------------------------------------------------------------- basics --


def test_basic_run_sorted_and_complete(tmp_path, fmt):
    jobs = jobs_grid(20, 15)
    shuffled = jobs[::-1][::3] + jobs[::-1][1::3] + jobs[::-1][2::3]
    r = make(jobfuncs.product, out_path(tmp_path, fmt), fmt=fmt, key_names=["a", "b"])
    s = r.run(shuffled)
    assert (s.seen, s.ran_ok, s.ran_failed, s.records) == (300, 300, 0, 300)
    recs = read_results(s.output_path)
    assert [x.key for x in recs] == jobs  # sorted by key, not completion order
    assert all(x.status == "ok" and x.value == x.key[0] * 31 + x.key[1] for x in recs)
    assert list(r.checkpoint_dir.glob("seg-*")) == []  # folded into the output


def test_output_is_deterministic_across_completion_orders(tmp_path, fmt):
    jobs = jobs_grid(30, 10)
    a = make(jobfuncs.product, tmp_path / "a" / f"o{SUFFIX[fmt]}", fmt=fmt, workers=3, chunk_size=7)
    b = make(jobfuncs.product, tmp_path / "b" / f"o{SUFFIX[fmt]}", fmt=fmt, workers=0)
    a.run(jobs[::-1])
    b.run(jobs)
    ra, rb = read_results(a.output_path), read_results(b.output_path)
    assert [(x.key, x.status, x.value) for x in ra] == [(x.key, x.status, x.value) for x in rb]


def test_empty_input(tmp_path, fmt):
    r = make(jobfuncs.product, out_path(tmp_path, fmt), fmt=fmt)
    s = r.run([])
    assert (s.seen, s.ran_ok, s.records) == (0, 0, 0)
    assert s.output_path.exists()
    assert read_results(s.output_path) == []
    assert r.results() == [] and r.status() == {}
    # and an empty generator, then a real run on the same store
    assert r.run(iter(())).records == 0
    assert r.run([(1, 2)]).records == 1


def test_job_that_raises_is_recorded_and_run_continues(tmp_path, fmt):
    r = make(jobfuncs.sometimes_raises, out_path(tmp_path, fmt), fmt=fmt)
    s = r.run([(i,) for i in range(50)])
    assert s.ran_failed == 10 and s.ran_ok == 40 and s.records_failed == 10
    recs = {x.key: x for x in read_results(s.output_path)}
    assert len(recs) == 50
    bad = recs[(13,)]
    assert bad.status == "error" and bad.value is None
    assert bad.error.startswith("ValueError: bad job 13\twith tab\nand newline")
    assert "Traceback" in bad.error and "sometimes_raises" in bad.error
    assert recs[(14,)] == Record((14,), "ok", 7.0, None, recs[(14,)].elapsed_s)


def test_failed_keys_distinguishable_and_retry(tmp_path, fmt):
    path = out_path(tmp_path, fmt)
    make(jobfuncs.sometimes_raises, path, fmt=fmt).run([(i,) for i in range(10)])
    r = make(jobfuncs.sometimes_raises, path, fmt=fmt)
    st = r.status()
    assert st[(3,)] == "error" and st[(8,)] == "error" and st[(4,)] == "ok"
    assert (10,) not in st  # unattempted: absent, not "error"

    # default resume: failures are remembered, not re-run
    s = r.run([(i,) for i in range(12)])
    assert (s.skipped_ok, s.skipped_failed, s.ran_ok, s.ran_failed) == (8, 2, 2, 0)

    # retry_failed with a function that now succeeds: record is superseded
    s = make(jobfuncs.trivial_first, path, fmt=fmt, retry_failed=True).run([(i,) for i in range(12)])
    assert (s.skipped_ok, s.skipped_failed, s.ran_ok) == (10, 0, 2)
    assert s.records == 12 and s.records_failed == 0
    assert {x.key: x.value for x in read_results(path)}[(3,)] == 3


def test_unserialisable_value_is_a_job_failure(tmp_path, fmt):
    s = make(jobfuncs.unserialisable, out_path(tmp_path, fmt), fmt=fmt).run([(0,), (1,), (2,)])
    recs = read_results(s.output_path)
    assert [x.status for x in recs] == ["ok", "error", "ok"]
    assert "not JSON serialisable" in recs[1].error
    assert recs[2].value == {"k": 2, "v": [1, 2.5, "x"]}


def test_mixed_key_types_roundtrip_and_duplicates(tmp_path, fmt):
    keys = [("b\tx", 2, None), ("a", 1.5, True), ("a", 1, False), ("ü", -1, None)]
    s = make(len, out_path(tmp_path, fmt), fmt=fmt, workers=0).run(keys + keys[:2])
    assert s.seen == 4 and s.duplicates == 2
    assert [x.key for x in read_results(s.output_path)] == [
        ("a", 1, False), ("a", 1.5, True), ("b\tx", 2, None), ("ü", -1, None)]


def test_bad_key_is_rejected(tmp_path):
    with pytest.raises(RunnerError, match="must be tuples"):
        make(len, tmp_path / "o.tsv.gz", workers=0).run([[1, 2]])
    with pytest.raises(RunnerError, match="str/int/float/bool/None"):
        make(len, tmp_path / "p.tsv.gz", workers=0).run([((1, 2),)])


def test_unpack_and_generator_input(tmp_path, fmt):
    gen = ((a, b) for a, b in itertools.product(range(5), range(4)))
    s = make(pow, out_path(tmp_path, fmt), fmt=fmt, unpack=True).run(gen, total=20)
    assert {x.key: x.value for x in read_results(s.output_path)}[(3, 2)] == 9


def test_progress_reports_eta_and_is_suppressible(tmp_path, capsys):
    buf = io.StringIO()
    make(jobfuncs.product, tmp_path / "a.tsv.gz", progress=True, progress_stream=buf,
         progress_interval=0.0).run(jobs_grid(10, 10))
    text = buf.getvalue()
    assert "100/100 (100.0%)" in text and "ETA" in text and "/s" in text
    make(jobfuncs.product, tmp_path / "b.tsv.gz", progress=True, progress_interval=0.0).run(jobs_grid(3, 3))
    assert "[ScoreRunner]" in capsys.readouterr().err  # default stream is stderr
    make(jobfuncs.product, tmp_path / "c.tsv.gz", progress=False).run(jobs_grid(3, 3))
    cap = capsys.readouterr()
    assert cap.err == "" and cap.out == ""


def test_auto_format_selection(tmp_path, monkeypatch):
    assert make(len, tmp_path / "x.tsv.gz").fmt == "tsv.gz"
    monkeypatch.setattr(runner, "HAVE_PYARROW", False)
    r = make(len, tmp_path / "x.parquet")
    assert r.fmt == "tsv.gz" and r.output_path.name == "x.tsv.gz"
    with pytest.raises(RunnerError, match="requires pyarrow"):
        make(len, tmp_path / "y.parquet", fmt="parquet")


# ------------------------------------------------------------- resumption --


def test_resume_skips_completed_in_process(tmp_path, fmt):
    path = out_path(tmp_path, fmt)
    log = tmp_path / "log.txt"
    f = jobfuncs.LoggedSlow(str(log), 0.0)
    first = [("a", i) for i in range(40)]
    make(f, path, fmt=fmt).run(first)
    log.unlink()
    s = make(f, path, fmt=fmt).run(first + [("b", i) for i in range(10)])
    assert (s.skipped_ok, s.ran_ok, s.records) == (40, 10, 50)
    assert sorted(log.read_text().split()) == sorted(f"b,{i}" for i in range(10))


CHILD = """
import sys
sys.path[:0] = [{lib!r}, {tests!r}]
import jobfuncs
from runner import ScoreRunner
f = jobfuncs.LoggedSlow({log!r}, 0.02, fail_mod=50)
jobs = [(g, i) for g in ("a", "bb") for i in range(200)]
ScoreRunner(f, {out!r}, fmt={fmt!r}, workers=2, chunk_size=2, flush_every=10,
            flush_interval=0.05, progress=False).run(jobs)
"""


def test_resume_after_sigkill(tmp_path, fmt):
    """kill -9 the whole process group mid-run, then resume.

    Asserts: the store is readable, everything in it is a job that really
    ran, no checkpointed job is executed again, and the final output is
    complete and correct.
    """
    here = Path(__file__).resolve().parent
    out = out_path(tmp_path, fmt)
    log1, log2 = tmp_path / "run1.log", tmp_path / "run2.log"
    code = textwrap.dedent(CHILD).format(
        lib=str(here.parent / "lib"), tests=str(here), log=str(log1), out=str(out), fmt=fmt)
    proc = subprocess.Popen([sys.executable, "-c", code], start_new_session=True)
    ckpt = Path(str(out) + ".ckpt")
    try:
        deadline = time.time() + 60
        while len(list(ckpt.glob("seg-*"))) < 4:  # wait for real checkpoints
            assert proc.poll() is None, "child finished before it could be killed"
            assert time.time() < deadline, "child never checkpointed"
            time.sleep(0.01)
    finally:
        os.killpg(proc.pid, signal.SIGKILL)  # parent *and* workers, no cleanup
        proc.wait()
    assert proc.returncode == -signal.SIGKILL
    assert not out.exists()  # never finalised

    # debris a kill could leave mid-write: must be ignored and cleaned up
    (ckpt / ".tmp-99999-seg-00009999.whatever").write_bytes(b"\x1f\x8b torn")

    all_jobs = [(g, i) for g in ("a", "bb") for i in range(200)]
    ran1 = {tuple(l.split(",")) for l in log1.read_text().split()}
    resumed = make(jobfuncs.LoggedSlow(str(log2), 0.0, fail_mod=50), out, fmt=fmt)
    before = resumed.status()  # store is readable straight after the kill
    assert 0 < len(before) < len(all_jobs)
    assert {(k[0], str(k[1])) for k in before} <= ran1  # nothing recorded that did not run

    s = resumed.run(all_jobs)
    ran2 = {tuple(l.split(",")) for l in log2.read_text().split()}
    assert ran2.isdisjoint({(k[0], str(k[1])) for k in before})  # no checkpointed job redone
    assert s.skipped_ok + s.skipped_failed == len(before)
    assert s.ran_ok + s.ran_failed == len(all_jobs) - len(before)
    assert not list(ckpt.glob(".tmp-*"))

    recs = read_results(out)
    assert [r.key for r in recs] == sorted(all_jobs)
    failed = [r.key for r in recs if r.status == "error"]
    assert failed == [("a", 0), ("a", 50), ("a", 100), ("a", 150)]
    assert all(r.value == len(r.key[0]) * 1000 + r.key[1] for r in recs if r.status == "ok")


def test_crash_between_output_write_and_segment_cleanup(tmp_path, fmt, monkeypatch):
    """Output durable but segments not yet deleted -> duplicates, newest wins."""
    path = out_path(tmp_path, fmt)
    r = make(jobfuncs.product, path, fmt=fmt)
    r.run(jobs_grid(4, 4))
    store = runner._Store(path, fmt, fsync=True)
    store.lock()
    store.append([('[0,0]', "ok", "123.0", None, 0.1), ('[9,9]', "error", None, "E", 0.2)])
    store.unlock()
    recs = {x.key: x for x in make(jobfuncs.product, path, fmt=fmt).results()}
    assert recs[(0, 0)].value == 123.0 and recs[(9, 9)].status == "error" and len(recs) == 17
    s = make(jobfuncs.product, path, fmt=fmt).run([])
    assert s.records == 17 and s.records_failed == 1


def test_corrupt_segment_fails_loudly(tmp_path, fmt):
    path = out_path(tmp_path, fmt)
    r = make(jobfuncs.product, path, fmt=fmt)
    r.run(jobs_grid(3, 3))
    data = path.read_bytes()
    path.write_bytes(data[: len(data) // 2])  # truncated output file
    with pytest.raises(StoreCorruptError, match=path.name):
        make(jobfuncs.product, path, fmt=fmt).run(jobs_grid(3, 3))
    with pytest.raises(StoreCorruptError):
        read_results(path)


def test_worker_death_is_reported_and_resumable(tmp_path, fmt):
    path = out_path(tmp_path, fmt)
    with pytest.raises(RunnerError, match="worker process died"):
        make(jobfuncs.die, path, fmt=fmt, chunk_size=1).run([(i,) for i in range(30)])
    st = make(jobfuncs.die, path, fmt=fmt).status()
    assert (7,) not in st and all(v == "ok" for v in st.values())


def test_concurrent_runners_are_refused(tmp_path):
    path = tmp_path / "o.tsv.gz"
    store = runner._Store(path, "tsv.gz", fsync=False)
    store.lock()
    try:
        with pytest.raises(RunnerError, match="locked by another"):
            make(len, path, workers=0).run([(1,)])
    finally:
        store.unlock()
    assert make(len, path, workers=0).run([(1,)]).records == 1


def test_tsv_output_is_plain_readable_tsv(tmp_path):
    s = make(jobfuncs.sometimes_raises, tmp_path / "o.tsv.gz", key_names=["i"]).run([(i,) for i in range(5)])
    lines = gzip.open(s.output_path, "rt").read().splitlines()
    assert lines[0].split("\t") == ["i", "status", "value", "error", "elapsed_s", "key_json"]
    assert len(lines) == 6 and all(len(l.split("\t")) == 6 for l in lines)
    assert lines[3].split("\t")[:3] == ["2", "ok", "1.0"]
    assert lines[4].split("\t")[1:3] == ["error", ""]


@pytest.mark.skipif(not runner.HAVE_PYARROW, reason="needs pyarrow")
def test_parquet_output_has_native_columns(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    s = make(jobfuncs.sometimes_raises, tmp_path / "o.parquet", key_names=["i"]).run([(i,) for i in range(5)])
    t = pq.read_table(s.output_path)
    assert t.column_names == ["i", "status", "value", "error", "elapsed_s", "key_json"]
    assert t.schema.field("i").type == pa.int64() and t.schema.field("value").type == pa.float64()
    assert t.column("value").to_pylist() == [0.0, 0.5, 1.0, None, 2.0]


@pytest.mark.parametrize("method", ["forkserver", "spawn"])
def test_non_fork_start_methods(tmp_path, method):
    s = make(jobfuncs.product, tmp_path / "o.tsv.gz", mp_context=method).run(jobs_grid(5, 5))
    assert s.ran_ok == 25
