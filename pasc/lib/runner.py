"""Parallel, checkpointed, resumable scoring of a large set of job keys.

Public API
----------
``ScoreRunner(func, output_path, ...)``  the harness; ``.run(jobs)`` -> ``RunSummary``
``ScoreRunner.results()``               everything recorded so far, sorted by key
``ScoreRunner.status()``                ``{key: "ok" | "error"}`` recorded so far
``ScoreRunner.finalize()``              fold checkpoint segments into the output file
``read_results(path)``                  read a finished output file -> ``List[Record]``
``Record``, ``RunSummary``, ``RunnerError``, ``StoreCorruptError``

Model
-----
A *job key* is a tuple of JSON scalars (``str``, ``int``, ``float``, ``bool``,
``None``; numpy scalars are converted).  ``func(key)`` (or ``func(*key)`` with
``unpack=True``) returns a JSON-serialisable *value* (numbers, strings, lists,
dicts; numpy scalars/arrays are converted).  One record is kept per key:
``(key, status, value, error, elapsed_s)`` with ``status`` ``"ok"`` or
``"error"``.

Crash safety - how the checkpoint works
---------------------------------------
Neither Parquet nor gzip can be appended to safely: a Parquet file is
unreadable until its footer is written and a torn gzip member poisons the
stream.  So nothing is ever appended *to a file*.  Instead the store is a
directory of immutable **segments** next to the output::

    <output>                    sorted, compacted result (derived; see below)
    <output>.ckpt/LOCK          flock()ed while a runner is active
    <output>.ckpt/seg-00000001.parquet   (or .tsv.gz)
    <output>.ckpt/seg-00000002.parquet
    ...

Appending a batch of results = writing one new segment by the classic
sequence *write temp file -> flush -> fsync(file) -> rename() onto the final
segment name -> fsync(directory)*.  ``rename`` is atomic on POSIX, so at any
instant - including the instant of a ``kill -9`` or power loss - every
``seg-*`` file is either absent or complete and durable.  The consequences:

* A crash can never corrupt data already checkpointed; the only possible
  debris is a ``.tmp-*`` file, which no reader looks at and the next run
  deletes.
* A key is treated as finished **only** if it is in a durable segment (or in
  the output file).  Results that were computed but not yet flushed when the
  process died are simply not recorded and are recomputed on resume.  The
  failure mode is therefore "at most ``flush_every`` jobs / ``flush_interval``
  seconds of work is redone", never "a job is believed done but its result is
  missing".
* The output file is rewritten (same temp+fsync+rename recipe) from *output +
  segments* at the end of each successful ``run()``, and only after that
  rename is durable are the folded segments deleted.  A crash between the two
  steps leaves records present twice; loading de-duplicates by key (newest
  wins), so that is harmless.
* Every read validates what it loads (Parquet footer/schema; gzip CRC and
  end-of-stream marker; field counts).  A file that fails validation raises
  ``StoreCorruptError`` naming it - it is never skipped silently, because
  skipping could silently drop finished work.

``fsync=False`` keeps atomicity against process death (``kill -9``, OOM) but
not against power loss / kernel panic; it exists for benchmarks and scratch
runs on slow filesystems.

Assumptions
-----------
* POSIX rename semantics on a local filesystem (the lock uses ``fcntl.flock``
  when available; NFS without lock support is not protected against two
  concurrent runners).
* ``func`` is deterministic per key and safe to re-run (jobs in flight at a
  crash are executed again).
* ``func`` and the keys are picklable.  ``func`` is pickled once per *chunk*
  of jobs, so it should be a module-level function or a small
  ``functools.partial``; pass heavyweight per-worker state through
  ``initializer``/``initargs`` instead.
* The set of finished keys (not their values) is held in memory during a run,
  and all records are held in memory while the final output is written.
* No module-level mutable state: everything lives on the ``ScoreRunner``
  instance and in the store directory.
"""

from __future__ import annotations

import concurrent.futures as cf
import gzip
import io
import itertools
import json
import math
import multiprocessing
import os
import sys
import time
import traceback
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from pathlib import Path
from typing import (
    IO,
    Any,
    Callable,
    Dict,
    Iterable,
    Iterator,
    List,
    NamedTuple,
    Optional,
    Sequence,
    Tuple,
    Union,
)

try:  # optional dependency
    import pyarrow as pa
    import pyarrow.parquet as pq

    HAVE_PYARROW = True
except Exception:  # pragma: no cover - exercised only without pyarrow
    pa = None  # type: ignore[assignment]
    pq = None  # type: ignore[assignment]
    HAVE_PYARROW = False

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX
    fcntl = None  # type: ignore[assignment]

__all__ = [
    "ScoreRunner",
    "RunSummary",
    "Record",
    "RunnerError",
    "StoreCorruptError",
    "read_results",
    "HAVE_PYARROW",
]

Key = Tuple[Any, ...]
PathLike = Union[str, "os.PathLike[str]"]
# internal row: (key_json, status, value_json | None, error | None, elapsed_s)
_Row = Tuple[str, str, Optional[str], Optional[str], float]

OK = "ok"
ERROR = "error"
_MAX_ERROR_CHARS = 4000


class RunnerError(RuntimeError):
    """The run itself (not an individual job) could not proceed."""


class StoreCorruptError(RunnerError):
    """A checkpoint segment or output file failed validation."""


class Record(NamedTuple):
    """One result. ``value`` is ``None`` for failures; ``error`` is ``None`` for successes."""

    key: Key
    status: str
    value: Any
    error: Optional[str]
    elapsed_s: float


@dataclass(frozen=True)
class RunSummary:
    """What one call to :meth:`ScoreRunner.run` did.

    ``seen`` = distinct keys in the input.  ``skipped_ok`` / ``skipped_failed``
    = keys not executed because an earlier run recorded them as ok / error.
    ``ran_ok`` / ``ran_failed`` = executed in this run.  ``records`` /
    ``records_failed`` describe the whole output file afterwards (which may
    include keys from earlier runs that were not in this input).
    ``checkpoint_s`` is wall time spent writing segments, ``finalize_s`` the
    time to write the sorted output.
    """

    output_path: Path
    fmt: str
    seen: int
    duplicates: int
    skipped_ok: int
    skipped_failed: int
    ran_ok: int
    ran_failed: int
    records: int
    records_failed: int
    elapsed_s: float
    checkpoint_s: float
    finalize_s: float
    n_segments: int


# --------------------------------------------------------------------------- #
# Encoding helpers (pure functions)
# --------------------------------------------------------------------------- #


def _json_default(obj: Any) -> Any:
    """Make numpy scalars/arrays and sets/tuples JSON-serialisable."""
    tolist = getattr(obj, "tolist", None)  # numpy scalars and arrays
    if callable(tolist):
        return tolist()
    if isinstance(obj, (set, frozenset)):
        return sorted(obj)
    raise TypeError(f"value of type {type(obj).__name__} is not JSON serialisable")


def _encode_key(key: Any) -> str:
    """Canonical JSON text for a key tuple; raises ``RunnerError`` on bad keys."""
    if not isinstance(key, tuple):
        raise RunnerError(f"job keys must be tuples, got {type(key).__name__}: {key!r}")
    items: List[Any] = []
    for x in key:
        if not isinstance(x, (str, int, float, bool, type(None))):
            item = getattr(x, "item", None)  # numpy scalar
            x = item() if callable(item) else x
            if not isinstance(x, (str, int, float, bool, type(None))):
                raise RunnerError(
                    f"job key elements must be str/int/float/bool/None, got "
                    f"{type(x).__name__} in {key!r}"
                )
        if isinstance(x, float) and not math.isfinite(x):
            raise RunnerError(f"job key elements must be finite, got {x!r} in {key!r}")
        items.append(x)
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))


def _decode_key(key_json: str) -> Key:
    return tuple(json.loads(key_json))


def _sort_token(key: Key) -> Tuple[Tuple[int, Any], ...]:
    """Total order over heterogeneous keys: None < numbers < strings."""
    out = []
    for x in key:
        if x is None:
            out.append((0, 0))
        elif isinstance(x, (bool, int, float)):
            out.append((1, x))
        else:
            out.append((2, str(x)))
    return tuple(out)


def _tsv_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def _tsv_unescape(s: str) -> str:
    if "\\" not in s:
        return s
    out: List[str] = []
    i, n = 0, len(s)
    table = {"t": "\t", "n": "\n", "r": "\r", "\\": "\\"}
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n and s[i + 1] in table:
            out.append(table[s[i + 1]])
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


# --------------------------------------------------------------------------- #
# Worker side (module-level so it pickles; no state)
# --------------------------------------------------------------------------- #


def _run_chunk(
    func: Callable[..., Any], unpack: bool, chunk: Sequence[Tuple[str, Key]]
) -> Tuple[List[_Row], float]:
    """Execute a chunk of jobs, converting every outcome to a plain-string row.

    Exceptions raised by ``func`` - and values that cannot be serialised - are
    recorded against the key; they never propagate.
    """
    t_chunk = time.perf_counter()
    rows: List[_Row] = []
    for key_json, key in chunk:
        t0 = time.perf_counter()
        try:
            value = func(*key) if unpack else func(key)
            value_json: Optional[str] = json.dumps(value, default=_json_default)
            rows.append((key_json, OK, value_json, None, time.perf_counter() - t0))
        except Exception as exc:  # noqa: BLE001 - per-job isolation is the point
            tb = traceback.format_exc()
            msg = f"{type(exc).__name__}: {exc}\n{tb}"
            if len(msg) > _MAX_ERROR_CHARS:
                head = f"{type(exc).__name__}: {exc}"[: _MAX_ERROR_CHARS // 2]
                msg = head + "\n...\n" + tb[-_MAX_ERROR_CHARS // 2 :]
            rows.append((key_json, ERROR, None, msg, time.perf_counter() - t0))
    return rows, time.perf_counter() - t_chunk


class _InlineExecutor:
    """``workers=0``: run chunks in the calling process (debugging, unpicklable funcs)."""

    def submit(self, fn: Callable[..., Any], *args: Any) -> "cf.Future[Any]":
        fut: "cf.Future[Any]" = cf.Future()
        try:
            fut.set_result(fn(*args))
        except BaseException as exc:  # noqa: BLE001
            fut.set_exception(exc)
        return fut

    def shutdown(self, wait: bool = True, cancel_futures: bool = False) -> None:
        return None


# --------------------------------------------------------------------------- #
# Durable file primitives
# --------------------------------------------------------------------------- #


def _fsync_dir(directory: Path) -> None:
    try:
        fd = os.open(str(directory), os.O_RDONLY)
    except OSError:  # pragma: no cover - e.g. Windows
        return
    try:
        os.fsync(fd)
    except OSError:  # pragma: no cover
        pass
    finally:
        os.close(fd)


def _atomic_write(path: Path, write: Callable[[Path], None], fsync: bool) -> None:
    """Create ``path`` atomically: it appears complete or not at all."""
    tmp = path.with_name(f".tmp-{os.getpid()}-{path.name}")
    try:
        write(tmp)
        if fsync:
            fd = os.open(str(tmp), os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise
    if fsync:
        _fsync_dir(path.parent)


_SEG_COLS = ("key_json", "status", "value", "error", "elapsed_s")


def _key_column(values: List[Any]) -> List[Any]:
    """Homogenise one key position for a typed column; mixed types -> text."""
    kinds = {type(v) for v in values if v is not None}
    if kinds <= {int} or kinds <= {str} or kinds <= {bool}:
        return values
    if kinds <= {int, float}:
        return [None if v is None else float(v) for v in values]
    return [None if v is None else (v if isinstance(v, str) else json.dumps(v)) for v in values]


def _native_values(rows: Sequence[_Row]) -> Optional[List[Any]]:
    """Decoded values if every ok value is a real number (not bool), else None."""
    out: List[Any] = []
    all_int = True
    for _, status, vj, _, _ in rows:
        if status != OK or vj is None:
            out.append(None)
            continue
        v = json.loads(vj)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return None
        all_int = all_int and isinstance(v, int)
        out.append(v)
    if not all_int:
        out = [None if v is None else float(v) for v in out]
    return out


def _key_columns(
    rows: Sequence[_Row], key_names: Optional[Sequence[str]]
) -> Tuple[List[str], List[List[Any]]]:
    keys = [_decode_key(r[0]) for r in rows]
    width = max((len(k) for k in keys), default=len(key_names or ()))
    if key_names is not None:
        if keys and width != len(key_names):
            raise RunnerError(
                f"key_names has {len(key_names)} names but keys have up to {width} elements"
            )
        names = list(key_names)
    else:
        names = [f"key_{i}" for i in range(width)]
    cols = [[k[i] if i < len(k) else None for k in keys] for i in range(len(names))]
    return names, cols


def _write_parquet(path: Path, rows: Sequence[_Row], key_names: Any, final: bool) -> None:
    arrays: List[Any] = []
    names: List[str] = []
    if final:
        knames, kcols = _key_columns(rows, key_names)
        for n, c in zip(knames, kcols):
            names.append(n)
            arrays.append(pa.array(_key_column(c)))
    names.append("status")
    arrays.append(pa.array([r[1] for r in rows], type=pa.string()))
    native = _native_values(rows) if final else None
    names.append("value")
    if native is not None and any(v is not None for v in native):
        arrays.append(pa.array(native))
    else:
        arrays.append(pa.array([r[2] for r in rows], type=pa.string()))
    names.append("error")
    arrays.append(pa.array([r[3] for r in rows], type=pa.string()))
    names.append("elapsed_s")
    arrays.append(pa.array([r[4] for r in rows], type=pa.float64()))
    names.append("key_json")
    arrays.append(pa.array([r[0] for r in rows], type=pa.string()))
    clash = {n for n in names if names.count(n) > 1}
    if clash:
        raise RunnerError(f"key_names clash with reserved column names: {sorted(clash)}")
    pq.write_table(pa.Table.from_arrays(arrays, names=names), str(path), compression="zstd")


def _read_parquet(path: Path) -> List[_Row]:
    try:
        table = pq.read_table(str(path), columns=list(_SEG_COLS))
        cols = {n: table.column(n).to_pylist() for n in _SEG_COLS}
        value_is_text = pa.types.is_string(table.schema.field("value").type) or pa.types.is_large_string(
            table.schema.field("value").type
        )
    except Exception as exc:  # noqa: BLE001 - any failure here means a bad file
        raise StoreCorruptError(f"{path}: unreadable Parquet store file ({exc})") from exc
    values = cols["value"]
    if not value_is_text:
        values = [None if v is None else json.dumps(v) for v in values]
    return list(zip(cols["key_json"], cols["status"], values, cols["error"], cols["elapsed_s"]))


def _write_tsv_gz(path: Path, rows: Sequence[_Row], key_names: Any, final: bool) -> None:
    knames: List[str] = []
    kcols: List[List[Any]] = []
    if final:
        knames, kcols = _key_columns(rows, key_names)
    header = knames + ["status", "value", "error", "elapsed_s", "key_json"]
    clash = {n for n in header if header.count(n) > 1}
    if clash:
        raise RunnerError(f"key_names clash with reserved column names: {sorted(clash)}")
    # mtime=0 keeps output bytes reproducible; level 1: checkpoints favour speed
    with open(path, "wb") as raw, gzip.GzipFile(
        fileobj=raw, mode="wb", compresslevel=6 if final else 1, mtime=0
    ) as gz, io.TextIOWrapper(gz, encoding="utf-8", newline="\n") as out:
        out.write("\t".join(header) + "\n")
        for i, (kj, status, vj, err, el) in enumerate(rows):
            cells = [
                "" if c[i] is None else _tsv_escape(c[i] if isinstance(c[i], str) else json.dumps(c[i]))
                for c in kcols
            ]
            cells += [
                status,
                "" if vj is None else vj,
                "" if err is None else _tsv_escape(err),
                repr(float(el)),
                kj,
            ]
            out.write("\t".join(cells) + "\n")
        out.flush()
        gz.flush()
        raw.flush()


def _read_tsv_gz(path: Path) -> List[_Row]:
    rows: List[_Row] = []
    try:
        with gzip.open(path, "rt", encoding="utf-8", newline="\n") as fh:
            header = fh.readline().rstrip("\n").split("\t")
            try:
                idx = [header.index(c) for c in _SEG_COLS]
            except ValueError:
                raise StoreCorruptError(
                    f"{path}: header {header!r} lacks required columns {_SEG_COLS}"
                ) from None
            ik, is_, iv, ie, it = idx
            width = len(header)
            for n, line in enumerate(fh, start=2):
                if not line.endswith("\n"):
                    raise StoreCorruptError(f"{path}:{n}: last line is not newline-terminated")
                cells = line[:-1].split("\t")
                if len(cells) != width or cells[is_] not in (OK, ERROR):
                    raise StoreCorruptError(f"{path}:{n}: malformed record")
                ok = cells[is_] == OK
                rows.append(
                    (
                        cells[ik],
                        cells[is_],
                        cells[iv] if ok else None,
                        None if ok else _tsv_unescape(cells[ie]),
                        float(cells[it]),
                    )
                )
    except StoreCorruptError:
        raise
    except (EOFError, OSError, UnicodeDecodeError, ValueError) as exc:
        # gzip.BadGzipFile is an OSError; EOFError = stream cut before its trailer
        raise StoreCorruptError(f"{path}: truncated or corrupt gzip store file ({exc})") from exc
    except Exception as exc:  # zlib.error
        raise StoreCorruptError(f"{path}: corrupt gzip store file ({exc})") from exc
    return rows


_FORMATS: Dict[str, Tuple[str, Callable[..., None], Callable[[Path], List[_Row]]]] = {
    "parquet": (".parquet", _write_parquet, _read_parquet),
    "tsv.gz": (".tsv.gz", _write_tsv_gz, _read_tsv_gz),
}


def _format_of(path: Path) -> Optional[str]:
    name = path.name.lower()
    if name.endswith(".parquet"):
        return "parquet"
    if name.endswith((".tsv.gz", ".tsv.gzip", ".txt.gz")):
        return "tsv.gz"
    return None


def _read_store_file(path: Path) -> List[_Row]:
    fmt = _format_of(path)
    if fmt is None:
        with open(path, "rb") as fh:
            fmt = "tsv.gz" if fh.read(2) == b"\x1f\x8b" else "parquet"
    if fmt == "parquet" and not HAVE_PYARROW:
        raise RunnerError(f"{path} is Parquet but pyarrow is not installed")
    return _FORMATS[fmt][2](path)


def _rows_to_records(rows: Iterable[_Row]) -> List[Record]:
    recs = [
        Record(_decode_key(kj), st, None if vj is None else json.loads(vj), err, el)
        for kj, st, vj, err, el in rows
    ]
    recs.sort(key=lambda r: _sort_token(r.key))
    return recs


def read_results(path: PathLike) -> List[Record]:
    """Read an output file written by :class:`ScoreRunner`, sorted by key.

    Works for both formats (chosen by suffix, else by magic bytes).  Raises
    :class:`StoreCorruptError` if the file is damaged.
    """
    return _rows_to_records(_read_store_file(Path(path)))


# --------------------------------------------------------------------------- #
# The segment store
# --------------------------------------------------------------------------- #


class _Store:
    """Directory of immutable result segments plus the compacted output file."""

    def __init__(self, output: Path, fmt: str, fsync: bool):
        self.output = output
        self.fmt = fmt
        self.fsync = fsync
        self.dir = output.with_name(output.name + ".ckpt")
        self._lock_fh: Optional[IO[bytes]] = None
        self._next_seq = 1

    # -- locking ---------------------------------------------------------- #
    def lock(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        fh = open(self.dir / "LOCK", "ab")
        if fcntl is not None:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                fh.close()
                raise RunnerError(
                    f"{self.dir} is locked by another running ScoreRunner; two runners "
                    "must not share one output path"
                ) from None
        self._lock_fh = fh
        # Debris from a killed writer: never referenced, safe to drop under the lock.
        for p in self.dir.glob(".tmp-*"):
            p.unlink(missing_ok=True)
        for p in self.output.parent.glob(f".tmp-*-{self.output.name}"):
            p.unlink(missing_ok=True)
        seqs = [self._seq(p) for p in self.segments()]
        self._next_seq = max(seqs, default=0) + 1

    def unlock(self) -> None:
        if self._lock_fh is not None:
            self._lock_fh.close()  # closing drops the flock
            self._lock_fh = None

    # -- reading ---------------------------------------------------------- #
    @staticmethod
    def _seq(path: Path) -> int:
        try:
            return int(path.name.split(".")[0].split("-")[1])
        except (IndexError, ValueError):
            raise StoreCorruptError(f"{path}: unexpected file name in checkpoint directory") from None

    def segments(self) -> List[Path]:
        if not self.dir.is_dir():
            return []
        return sorted(self.dir.glob("seg-*"), key=self._seq)

    def load(self) -> Dict[str, _Row]:
        """All records, newest wins: output file first, then segments in order."""
        rows: Dict[str, _Row] = {}
        if self.output.exists():
            for r in _read_store_file(self.output):
                rows[r[0]] = r
        for seg in self.segments():
            for r in _read_store_file(seg):
                rows[r[0]] = r
        return rows

    # -- writing ---------------------------------------------------------- #
    def append(self, rows: Sequence[_Row]) -> None:
        """Durably record a batch as one new immutable segment."""
        if not rows:
            return
        suffix, writer, _ = _FORMATS[self.fmt]
        path = self.dir / f"seg-{self._next_seq:08d}{suffix}"
        _atomic_write(path, lambda tmp: writer(tmp, rows, None, False), self.fsync)
        self._next_seq += 1

    def finalize(self, key_names: Optional[Sequence[str]]) -> Tuple[int, int]:
        """Write the sorted output from output+segments, then drop the segments.

        Returns ``(records, failed_records)``.
        """
        segs = self.segments()
        rows = self.load()
        if not segs and self.output.exists():
            ordered = list(rows.values())
        else:
            ordered = sorted(rows.values(), key=lambda r: _sort_token(_decode_key(r[0])))
            writer = _FORMATS[self.fmt][1]
            self.output.parent.mkdir(parents=True, exist_ok=True)
            _atomic_write(
                self.output, lambda tmp: writer(tmp, ordered, key_names, True), self.fsync
            )
            # Only now, with the output durable, may the folded segments go.
            for seg in segs:
                seg.unlink()
            if self.fsync:
                _fsync_dir(self.dir)
        return len(ordered), sum(1 for r in ordered if r[1] == ERROR)


# --------------------------------------------------------------------------- #
# Progress
# --------------------------------------------------------------------------- #


def _fmt_duration(seconds: float) -> str:
    if not math.isfinite(seconds) or seconds < 0:
        return "?"
    s = int(round(seconds))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}"


class _Progress:
    """Rate-limited progress lines with ETA; a no-op when disabled."""

    def __init__(self, enabled: bool, stream: Optional[IO[str]], interval: float, total: Optional[int]):
        self.enabled = enabled
        self.stream = stream if stream is not None else sys.stderr
        self.interval = interval
        self.total = total
        self.t0 = time.monotonic()
        self._last = 0.0
        self._tty = bool(getattr(self.stream, "isatty", lambda: False)())

    def update(self, skipped: int, ok: int, failed: int, final: bool = False) -> None:
        if not self.enabled:
            return
        now = time.monotonic()
        if not final and now - self._last < self.interval:
            return
        self._last = now
        ran = ok + failed
        done = skipped + ran
        elapsed = now - self.t0
        rate = ran / elapsed if elapsed > 0 else 0.0
        if self.total:
            pct = 100.0 * done / self.total
            head = f"{done:,}/{self.total:,} ({pct:5.1f}%)"
            remaining = max(self.total - done, 0)
            eta = _fmt_duration(remaining / rate) if rate > 0 else ("0:00:00" if not remaining else "?")
        else:
            head, eta = f"{done:,}", "?"
        line = (
            f"[ScoreRunner] {head} ok={ok:,} failed={failed:,} skipped={skipped:,} "
            f"{rate:,.0f}/s elapsed {_fmt_duration(elapsed)} ETA {eta}"
        )
        try:
            if self._tty:
                self.stream.write("\r" + line + ("\n" if final else ""))
            else:
                self.stream.write(line + "\n")
            self.stream.flush()
        except (OSError, ValueError):  # closed pipe must not kill a long run
            self.enabled = False


# --------------------------------------------------------------------------- #
# The runner
# --------------------------------------------------------------------------- #


class ScoreRunner:
    """Score many job keys in parallel with crash-safe checkpointing.

    Parameters
    ----------
    func
        The scoring callable: ``func(key) -> value`` (``func(*key)`` when
        ``unpack=True``).  Must be picklable unless ``workers=0``.  Any
        ``Exception`` it raises is recorded against the key (status
        ``"error"``, with the traceback) and the run continues.
    output_path
        The final, key-sorted result file.  Checkpoint segments live in
        ``<output_path>.ckpt/``.
    workers
        Process count; default ``os.cpu_count()``.  ``0`` runs jobs in the
        calling process (no pickling, handy for debugging).
    fmt
        ``"parquet"``, ``"tsv.gz"`` or ``"auto"`` (default).  ``auto`` picks
        ``tsv.gz`` if the path ends in ``.tsv.gz``/``.txt.gz``, else Parquet
        when pyarrow is importable, else gzipped TSV - in which case a
        ``.parquet`` suffix on ``output_path`` is replaced by ``.tsv.gz`` so
        the file name never lies about its content (see ``.output_path``).
    key_names
        Column names for the key elements in the output (default
        ``key_0..key_n``).
    chunk_size
        Jobs per task sent to a worker.  ``None`` (default) adapts so a chunk
        takes roughly ``target_chunk_s`` seconds, which keeps IPC overhead
        negligible for trivial jobs and latency low for slow ones.
    flush_every, flush_interval
        A checkpoint segment is written when this many results are buffered
        or this many seconds have passed since the last flush, whichever
        comes first.  These bound the work redone after a crash.
    fsync
        fsync segment/output files and their directory (see module docs).
    retry_failed
        On resume, re-run keys whose recorded status is ``"error"``
        (default: skip them; they stay recorded as failed).
    progress, progress_interval, progress_stream
        Progress lines with rate and ETA on ``sys.stderr`` (or the given
        stream); ``progress=False`` silences them completely.
    mp_context
        A ``multiprocessing`` context or start-method name; default is the
        platform default.
    initializer, initargs
        Passed to ``ProcessPoolExecutor`` for per-worker setup.

    Output columns: one per key element, then ``status``, ``value``,
    ``error``, ``elapsed_s``, ``key_json``.  In Parquet, ``value`` is a native
    int64/float64 column when every successful value is a number, otherwise
    JSON text; in TSV it is always JSON text (so plain numbers read as
    numbers).  ``key_json`` is the exact key and is what resume matches on.
    Rows are sorted by key (None < numbers < strings, element-wise), so the
    output is byte-for-byte independent of completion order for a given set
    of records (``elapsed_s`` aside).
    """

    def __init__(
        self,
        func: Callable[..., Any],
        output_path: PathLike,
        *,
        workers: Optional[int] = None,
        fmt: str = "auto",
        key_names: Optional[Sequence[str]] = None,
        unpack: bool = False,
        chunk_size: Optional[int] = None,
        target_chunk_s: float = 0.2,
        max_chunk_size: int = 5000,
        flush_every: int = 20000,
        flush_interval: float = 5.0,
        fsync: bool = True,
        retry_failed: bool = False,
        progress: bool = True,
        progress_interval: float = 1.0,
        progress_stream: Optional[IO[str]] = None,
        mp_context: Union[None, str, multiprocessing.context.BaseContext] = None,
        initializer: Optional[Callable[..., None]] = None,
        initargs: Tuple[Any, ...] = (),
    ) -> None:
        if not callable(func):
            raise TypeError("func must be callable")
        if workers is None:
            workers = os.cpu_count() or 1
        if workers < 0:
            raise ValueError("workers must be >= 0")
        if chunk_size is not None and chunk_size < 1:
            raise ValueError("chunk_size must be >= 1")
        if flush_every < 1 or flush_interval < 0 or max_chunk_size < 1:
            raise ValueError("flush_every/max_chunk_size must be >= 1 and flush_interval >= 0")
        if fmt not in ("auto", "parquet", "tsv.gz"):
            raise ValueError(f"fmt must be 'auto', 'parquet' or 'tsv.gz', not {fmt!r}")

        path = Path(output_path)
        if fmt == "auto":
            fmt = _format_of(path) or ("parquet" if HAVE_PYARROW else "tsv.gz")
            if fmt == "parquet" and not HAVE_PYARROW:
                fmt = "tsv.gz"
                path = path.with_name(path.name[: -len(".parquet")] + ".tsv.gz")
        if fmt == "parquet" and not HAVE_PYARROW:
            raise RunnerError("fmt='parquet' requires pyarrow, which is not installed")

        self.func = func
        self.output_path: Path = path
        self.fmt: str = fmt
        self.workers = workers
        self.key_names = list(key_names) if key_names is not None else None
        self.unpack = unpack
        self.chunk_size = chunk_size
        self.target_chunk_s = target_chunk_s
        self.max_chunk_size = max_chunk_size
        self.flush_every = flush_every
        self.flush_interval = flush_interval
        self.retry_failed = retry_failed
        self.progress = progress
        self.progress_interval = progress_interval
        self.progress_stream = progress_stream
        self.mp_context = (
            multiprocessing.get_context(mp_context) if isinstance(mp_context, str) else mp_context
        )
        self.initializer = initializer
        self.initargs = initargs
        self._store = _Store(path, fmt, fsync)

    # -- inspection ------------------------------------------------------- #
    @property
    def checkpoint_dir(self) -> Path:
        """Directory holding the checkpoint segments."""
        return self._store.dir

    def results(self) -> List[Record]:
        """Every record currently durable (output file + segments), sorted by key."""
        return _rows_to_records(self._store.load().values())

    def status(self) -> Dict[Key, str]:
        """``{key: "ok" | "error"}`` for every recorded key; unattempted keys are absent."""
        return {_decode_key(kj): r[1] for kj, r in self._store.load().items()}

    def finalize(self) -> Path:
        """Fold checkpoint segments into the sorted output file (e.g. after an
        interrupted run whose partial results are wanted). Returns its path."""
        self._store.lock()
        try:
            self._store.finalize(self.key_names)
        finally:
            self._store.unlock()
        return self.output_path

    # -- execution -------------------------------------------------------- #
    def run(self, jobs: Iterable[Key], total: Optional[int] = None) -> RunSummary:
        """Score every key in ``jobs`` not already recorded, then write the output.

        ``jobs`` is consumed lazily (at most a few chunks ahead of the
        workers), so it may be a generator over a huge cross-product; pass
        ``total`` to get percentages and an ETA when it has no ``len()``.
        Duplicate keys within ``jobs`` are executed once.

        Raises
        ------
        RunnerError
            Bad key, a worker process died (segfault/OOM-kill), ``func`` could
            not be pickled, or the store is locked.  Results completed before
            the failure are flushed first, so a re-run resumes.
        StoreCorruptError
            An existing store file failed validation.
        KeyboardInterrupt
            Re-raised after flushing completed results.
        """
        t_start = time.monotonic()
        store = self._store
        store.lock()
        try:
            return self._run_locked(jobs, total, t_start)
        finally:
            store.unlock()

    def _run_locked(self, jobs: Iterable[Key], total: Optional[int], t_start: float) -> RunSummary:
        store = self._store
        known: Dict[str, str] = {kj: r[1] for kj, r in store.load().items()}
        if total is None:
            try:
                total = len(jobs)  # type: ignore[arg-type]
            except TypeError:
                total = None

        counts = {"seen": 0, "dup": 0, "skip_ok": 0, "skip_err": 0, "ok": 0, "err": 0}
        seen: set = set()

        def pending() -> Iterator[Tuple[str, Key]]:
            for key in jobs:
                kj = _encode_key(key)
                if kj in seen:
                    counts["dup"] += 1
                    continue
                seen.add(kj)
                counts["seen"] += 1
                prior = known.get(kj)
                if prior == OK:
                    counts["skip_ok"] += 1
                elif prior == ERROR and not self.retry_failed:
                    counts["skip_err"] += 1
                else:
                    yield kj, key

        todo = pending()
        progress = _Progress(self.progress, self.progress_stream, self.progress_interval, total)
        buffer: List[_Row] = []
        ckpt_s = 0.0
        n_segments = 0
        last_flush = time.monotonic()

        def flush() -> None:
            nonlocal ckpt_s, n_segments, last_flush
            if buffer:
                t0 = time.perf_counter()
                store.append(buffer)
                ckpt_s += time.perf_counter() - t0
                n_segments += 1
                buffer.clear()
            last_flush = time.monotonic()

        n_workers = self.workers
        executor: Any
        if n_workers == 0:
            executor = _InlineExecutor()
            max_in_flight = 1
        else:
            executor = cf.ProcessPoolExecutor(
                max_workers=n_workers,
                mp_context=self.mp_context,
                initializer=self.initializer,
                initargs=self.initargs,
            )
            max_in_flight = n_workers * 3
        chunk = float(self.chunk_size or 1)
        in_flight: Dict["cf.Future[Any]", int] = {}
        exhausted = False
        clean = False
        try:
            while True:
                while not exhausted and len(in_flight) < max_in_flight:
                    size = max(1, int(chunk))
                    if self.chunk_size is None and total:
                        # never let one chunk starve the other workers
                        size = min(size, max(1, total // max(1, n_workers * 4)))
                    batch = list(itertools.islice(todo, size))
                    if not batch:
                        exhausted = True
                        break
                    in_flight[executor.submit(_run_chunk, self.func, self.unpack, batch)] = len(batch)
                if not in_flight:
                    break
                done, _ = cf.wait(
                    in_flight, timeout=min(self.progress_interval, 0.5), return_when=cf.FIRST_COMPLETED
                )
                for fut in done:
                    n_sent = in_flight.pop(fut)
                    try:
                        rows, wall = fut.result()
                    except BrokenProcessPool as exc:
                        raise RunnerError(
                            "a worker process died abruptly (segfault, os._exit or OOM kill); "
                            "completed results were checkpointed - re-run to resume. The jobs "
                            "that were in flight are not recorded and will be retried."
                        ) from exc
                    except Exception as exc:  # pickling of func/keys, initializer failure
                        raise RunnerError(
                            f"a chunk could not be dispatched or returned ({type(exc).__name__}: "
                            f"{exc}); func and keys must be picklable (use workers=0 for "
                            "lambdas/closures)"
                        ) from exc
                    buffer.extend(rows)
                    for r in rows:
                        counts["ok" if r[1] == OK else "err"] += 1
                    if self.chunk_size is None and wall > 0:
                        ideal = n_sent * self.target_chunk_s / wall
                        chunk = min(max(ideal, chunk / 2.0, 1.0), chunk * 4.0, float(self.max_chunk_size))
                    elif self.chunk_size is None:
                        chunk = min(chunk * 4.0, float(self.max_chunk_size))
                if len(buffer) >= self.flush_every or (
                    buffer and time.monotonic() - last_flush >= self.flush_interval
                ):
                    flush()
                progress.update(counts["skip_ok"] + counts["skip_err"], counts["ok"], counts["err"])
            clean = True
        finally:
            # Stop feeding workers first, then persist what we already hold -
            # on *any* exit path, including KeyboardInterrupt.
            executor.shutdown(wait=clean, cancel_futures=True)
            flush()

        t0 = time.perf_counter()
        n_records, n_failed = store.finalize(self.key_names)
        finalize_s = time.perf_counter() - t0
        progress.update(counts["skip_ok"] + counts["skip_err"], counts["ok"], counts["err"], final=True)
        return RunSummary(
            output_path=self.output_path,
            fmt=self.fmt,
            seen=counts["seen"],
            duplicates=counts["dup"],
            skipped_ok=counts["skip_ok"],
            skipped_failed=counts["skip_err"],
            ran_ok=counts["ok"],
            ran_failed=counts["err"],
            records=n_records,
            records_failed=n_failed,
            elapsed_s=time.monotonic() - t_start,
            checkpoint_s=ckpt_s,
            finalize_s=finalize_s,
            n_segments=n_segments,
        )
