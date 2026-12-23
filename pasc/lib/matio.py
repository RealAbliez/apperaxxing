"""Robust readers for labelled numeric matrices: GCT (v1.2 / v1.3) and delimited text.

Public API
----------
``read_gct`` / ``iter_gct``            GCT v1.2 and v1.3 (Broad "gene cluster text").
``read_delimited`` / ``iter_delimited`` tolerant TSV/CSV reader.
``open_text``                          gzip-/BOM-/newline-transparent text opener.
``MatrixFormatError``                  raised for every malformed-input condition.

Design assumptions (all readers)
--------------------------------
* Input is UTF-8 (a UTF-8 BOM is stripped) unless ``encoding`` says otherwise.
* gzip is detected from the two magic bytes ``1f 8b``, never from the file
  name, so ``foo.txt`` that is really gzipped (and ``foo.gz`` that is not)
  both work.
* ``\\n``, ``\\r\\n`` and bare ``\\r`` line endings may be mixed freely.
* Readers *stream*: ``iter_*`` hold one row at a time; ``read_*`` hold only the
  output arrays (plus, for ``dtype="auto"`` delimited input, the raw cell text
  until column types can be decided - see ``read_delimited``).
* Malformed input raises :class:`MatrixFormatError` carrying the path and the
  1-based physical line number. Nothing is ever returned partially: ``read_*``
  either return the complete matrix or raise.  The ``iter_*`` generators are
  necessarily incremental, so a consumer must treat an exception as
  invalidating every row it has already received.

GCT layout (verified against the Broad's reference parser, cmapPy
``pandasGEXpress/parse_gct.py``, and the GenePattern/GSEA format description)
---------------------------------------------------------------------------
v1.2::

    #1.2
    <n_rows> TAB <n_cols>
    Name TAB Description TAB <col id 1> ... <col id n_cols>
    <row id> TAB <description> TAB <value 1> ... <value n_cols>      (x n_rows)

v1.3::

    #1.3
    <n_rows> TAB <n_cols> TAB <n_row_meta> TAB <n_col_meta>
    id TAB <row-meta field names x n_row_meta> TAB <col ids x n_cols>
    <col-meta field name> TAB <filler x n_row_meta> TAB <values x n_cols>   (x n_col_meta)
    <row id> TAB <row-meta values x n_row_meta> TAB <values x n_cols>       (x n_rows)

The counts on line 2 are *data* rows/columns and exclude the id row/column
and all metadata.  v1.2 is exposed as the special case of v1.3 with one row
metadata field (whatever the header calls it, normally ``Description``) and
no column metadata.
"""

from __future__ import annotations

import csv
import gzip
import io
import os
from array import array
from dataclasses import dataclass, field
from typing import (
    IO,
    Dict,
    Iterator,
    List,
    Optional,
    Sequence,
    Tuple,
    Union,
)

import numpy as np

__all__ = [
    "MatrixFormatError",
    "GctHeader",
    "GctMatrix",
    "DelimitedHeader",
    "DelimitedMatrix",
    "DEFAULT_NA_VALUES",
    "open_text",
    "iter_gct",
    "read_gct",
    "iter_delimited",
    "read_delimited",
]

PathLike = Union[str, "os.PathLike[str]"]

#: Cell texts (after stripping surrounding whitespace) read as missing (NaN).
#: This is the cmapPy NaN list plus the empty string, minus ``-666`` (the CMap
#: *metadata* null, which is a legitimate number in a data block; pass
#: ``na_values=DEFAULT_NA_VALUES | {"-666"}`` to opt in).
DEFAULT_NA_VALUES: frozenset = frozenset(
    {
        "", "NA", "na", "N/A", "n/a", "#N/A", "#NA", "#N/A!", "NaN", "nan", "NAN",
        "-NaN", "-nan", "NULL", "null", "None", "none", "#VALUE!",
    }
)


class MatrixFormatError(ValueError):
    """Malformed matrix file.

    Attributes
    ----------
    path : str
        File the error refers to (``"<stream>"`` if unknown).
    line : int or None
        1-based physical line number, when one applies.
    """

    def __init__(self, message: str, path: object = "<stream>", line: Optional[int] = None):
        self.path = str(path)
        self.line = line
        where = self.path if line is None else f"{self.path}:{line}"
        super().__init__(f"{where}: {message}")


# --------------------------------------------------------------------------- #
# Low-level text access
# --------------------------------------------------------------------------- #


def open_text(path: PathLike, encoding: str = "utf-8-sig") -> IO[str]:
    """Open ``path`` for text reading, transparently un-gzipping.

    gzip is detected from the magic bytes.  The stream is opened with
    ``newline=""`` so line endings are *not* translated: iterating it yields
    lines terminated by any of ``\\n``, ``\\r\\n`` or ``\\r`` (mixed endings are
    fine) and the terminator is left on the line for the caller to strip.  The
    default ``utf-8-sig`` codec drops a leading UTF-8 BOM if present.

    Raises ``FileNotFoundError``/``OSError`` unchanged for I/O problems.
    """
    raw = open(path, "rb")
    try:
        magic = raw.read(2)
        raw.seek(0)
        binary: IO[bytes] = gzip.GzipFile(fileobj=raw) if magic == b"\x1f\x8b" else raw  # type: ignore[assignment]
        return io.TextIOWrapper(binary, encoding=encoding, newline="")
    except BaseException:
        raw.close()
        raise


class _Lines:
    """Line feeder with physical line numbers and uniform error wrapping.

    Yields lines with the terminator removed.  Decode errors, truncated or
    corrupt gzip streams and embedded NUL bytes are converted to
    :class:`MatrixFormatError` so a damaged file can never look like a short
    but valid one.
    """

    def __init__(self, handle: IO[str], path: object):
        self._handle = handle
        self._it = iter(handle)
        self.path = path
        self.line_no = 0

    def __iter__(self) -> "_Lines":
        return self

    def __next__(self) -> str:
        try:
            line = next(self._it)
        except StopIteration:
            raise
        except UnicodeDecodeError as exc:
            raise MatrixFormatError(
                f"text is not valid {exc.encoding}: {exc.reason} at byte {exc.start}",
                self.path,
                self.line_no + 1,
            ) from exc
        except (EOFError, gzip.BadGzipFile, OSError) as exc:
            # zlib.error is not an OSError, handled below
            raise MatrixFormatError(
                f"compressed stream is truncated or corrupt ({exc})", self.path, self.line_no + 1
            ) from exc
        except Exception as exc:  # zlib.error and friends
            if type(exc).__module__ == "zlib":
                raise MatrixFormatError(
                    f"compressed stream is corrupt ({exc})", self.path, self.line_no + 1
                ) from exc
            raise
        self.line_no += 1
        if "\x00" in line:
            raise MatrixFormatError(
                "NUL byte in text (binary file, or UTF-16 read as UTF-8?)", self.path, self.line_no
            )
        if line.endswith("\r\n"):
            return line[:-2]
        if line.endswith("\n") or line.endswith("\r"):
            return line[:-1]
        return line


def _parse_float(text: str, na_values: frozenset) -> float:
    """Parse one cell. Raises ``ValueError`` if it is neither numeric nor NA."""
    s = text.strip()
    if s in na_values:
        return float("nan")
    if "_" in s:  # float() accepts "1_000"; a data file containing that is suspect
        raise ValueError(text)
    return float(s)


def _numeric_na_tokens(na_values: frozenset) -> bool:
    """True if some NA token is itself a number (e.g. ``-666``), in which case
    the bulk conversion below would wrongly read it as data."""
    for tok in na_values:
        try:
            if float(tok) == float(tok):  # parses, and is not NaN
                return True
        except ValueError:
            continue
    return False


def _row_to_floats(cells: Sequence[str], na_values: frozenset, bulk_ok: bool) -> np.ndarray:
    """Convert a row of cell texts to float64.

    Fast path (``bulk_ok``): numpy's bulk str->float conversion, which uses
    the same grammar as ``float``.  It fails on NA tokens, in which case the
    exact per-cell path runs.  Raises ``ValueError`` if a cell is neither
    numeric nor an NA token.
    """
    if bulk_ok and not any("_" in c for c in cells):
        try:
            return np.array(cells, dtype=np.float64)
        except ValueError:
            pass
    return np.array([_parse_float(c, na_values) for c in cells], dtype=np.float64)


def _first_bad_cell(cells: Sequence[str], na_values: frozenset) -> int:
    for i, c in enumerate(cells):
        try:
            _parse_float(c, na_values)
        except ValueError:
            return i
    return -1


def _dedupe(names: Sequence[str]) -> List[str]:
    """Make names unique pandas-style: ``a, a, a -> a, a.1, a.2``.

    A generated name never collides with a name that is literally present
    (``a, a, a.1 -> a, a.2, a.1``).
    """
    taken = set(names)
    seen: Dict[str, int] = {}
    used: set = set()
    out: List[str] = []
    for name in names:
        if name not in used:
            used.add(name)
            out.append(name)
            continue
        n = seen.get(name, 0)
        while True:
            n += 1
            cand = f"{name}.{n}"
            if cand not in taken and cand not in used:
                break
        seen[name] = n
        used.add(cand)
        out.append(cand)
    return out


# --------------------------------------------------------------------------- #
# GCT
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class GctHeader:
    """Everything in a GCT file that precedes the data rows.

    ``col_meta[name][j]`` is the (string) value of column-metadata field
    ``name`` for column ``j``; empty for v1.2.  ``row_meta_names`` is
    ``("Description",)`` (or whatever line 3 calls it) for v1.2.
    """

    version: str
    n_rows: int
    n_cols: int
    row_meta_names: Tuple[str, ...]
    col_ids: Tuple[str, ...]
    col_meta: Dict[str, Tuple[str, ...]] = field(default_factory=dict)


@dataclass
class GctMatrix:
    """A fully loaded GCT file.

    ``data`` has shape ``(n_rows, n_cols)``, dtype float64 and is
    Fortran-ordered (column-major): ``data[:, j]`` is a contiguous view of
    column ``j``.  ``row_meta[name]`` is a list of ``n_rows`` strings.
    """

    header: GctHeader
    row_ids: List[str]
    row_meta: Dict[str, List[str]]
    data: np.ndarray

    @property
    def col_ids(self) -> Tuple[str, ...]:
        return self.header.col_ids

    @property
    def shape(self) -> Tuple[int, int]:
        return self.data.shape  # type: ignore[return-value]


def _gct_header(lines: _Lines, strict_ids: bool) -> GctHeader:
    path = lines.path

    def need(what: str) -> str:
        try:
            return next(lines)
        except StopIteration:
            raise MatrixFormatError(
                f"unexpected end of file: missing {what}"
                + (" (file is empty)" if lines.line_no == 0 else ""),
                path,
                lines.line_no + 1,
            ) from None

    # Line 1: version.  Spreadsheet exports pad header lines with trailing
    # tabs; that (and only that) is forgiven on lines 1-2.
    version_line = need("version line").rstrip("\t ")
    if version_line not in ("#1.2", "#1.3"):
        raise MatrixFormatError(
            f"not a GCT file: line 1 must be '#1.2' or '#1.3', got {version_line[:40]!r}",
            path,
            1,
        )
    version = version_line[1:]

    dims_line = need("dimensions line").rstrip("\t ")
    parts = dims_line.split("\t") if "\t" in dims_line else dims_line.split()
    want = 2 if version == "1.2" else 4
    if len(parts) != want:
        raise MatrixFormatError(
            f"GCT {version} dimensions line must have {want} integers "
            + ("(rows, cols)" if want == 2 else "(rows, cols, row-metadata fields, col-metadata fields)")
            + f", got {len(parts)}: {dims_line[:60]!r}",
            path,
            2,
        )
    try:
        dims = [int(p) for p in parts]
    except ValueError:
        raise MatrixFormatError(
            f"dimensions line has a non-integer field: {dims_line[:60]!r}", path, 2
        ) from None
    if any(d < 0 for d in dims):
        raise MatrixFormatError(f"negative dimension: {dims_line[:60]!r}", path, 2)
    n_rows, n_cols = dims[0], dims[1]
    n_rmeta, n_cmeta = (1, 0) if version == "1.2" else (dims[2], dims[3])

    width = 1 + n_rmeta + n_cols
    head = need("column header line").split("\t")
    if len(head) != width:
        raise MatrixFormatError(
            f"header line has {len(head)} tab-separated fields; dimensions line implies {width} "
            f"(1 id + {n_rmeta} row-metadata + {n_cols} data columns)",
            path,
            3,
        )
    row_meta_names = tuple(head[1 : 1 + n_rmeta])
    col_ids = tuple(head[1 + n_rmeta :])
    if strict_ids:
        _check_unique(col_ids, "column id", path, 3)
        _check_unique(row_meta_names, "row-metadata field name", path, 3)

    col_meta: Dict[str, Tuple[str, ...]] = {}
    for _ in range(n_cmeta):
        cells = need(f"column-metadata row {len(col_meta) + 1} of {n_cmeta}").split("\t")
        if len(cells) != width:
            raise MatrixFormatError(
                f"column-metadata row has {len(cells)} fields, expected {width}",
                path,
                lines.line_no,
            )
        if cells[0] in col_meta:
            raise MatrixFormatError(
                f"duplicate column-metadata field name {cells[0]!r}", path, lines.line_no
            )
        col_meta[cells[0]] = tuple(cells[1 + n_rmeta :])

    return GctHeader(version, n_rows, n_cols, row_meta_names, col_ids, col_meta)


def _check_unique(names: Sequence[str], what: str, path: object, line: int) -> None:
    if len(set(names)) != len(names):
        seen: set = set()
        for n in names:
            if n in seen:
                raise MatrixFormatError(
                    f"duplicate {what} {n!r} (pass strict_ids=False to allow)", path, line
                )
            seen.add(n)


def _gct_rows(
    lines: _Lines, header: GctHeader, na_values: frozenset, strict_ids: bool
) -> Iterator[Tuple[str, List[str], np.ndarray]]:
    path = lines.path
    n_rmeta = len(header.row_meta_names)
    width = 1 + n_rmeta + header.n_cols
    seen: set = set()
    bulk_ok = not _numeric_na_tokens(na_values)
    n = 0
    for line in lines:
        if n == header.n_rows:
            # Only blank lines may follow the declared number of rows.
            if line.strip() == "":
                continue
            raise MatrixFormatError(
                f"more data rows than the {header.n_rows} declared on line 2", path, lines.line_no
            )
        cells = line.split("\t")
        if len(cells) != width:
            hint = " (blank line inside the data block)" if line.strip() == "" else ""
            raise MatrixFormatError(
                f"data row {n + 1} has {len(cells)} tab-separated fields, expected {width}{hint}",
                path,
                lines.line_no,
            )
        rid = cells[0]
        if strict_ids:
            if rid in seen:
                raise MatrixFormatError(
                    f"duplicate row id {rid!r} (pass strict_ids=False to allow)",
                    path,
                    lines.line_no,
                )
            seen.add(rid)
        values = cells[1 + n_rmeta :]
        try:
            row = _row_to_floats(values, na_values, bulk_ok)
        except ValueError:
            j = _first_bad_cell(values, na_values)
            raise MatrixFormatError(
                f"non-numeric value {values[j]!r} in row {rid!r}, column {header.col_ids[j]!r}",
                path,
                lines.line_no,
            ) from None
        n += 1
        yield rid, cells[1 : 1 + n_rmeta], row
    if n != header.n_rows:
        raise MatrixFormatError(
            f"file ends after {n} data rows but line 2 declares {header.n_rows} (truncated file?)",
            path,
            lines.line_no,
        )


def iter_gct(
    path: PathLike,
    *,
    na_values: frozenset = DEFAULT_NA_VALUES,
    strict_ids: bool = True,
    encoding: str = "utf-8-sig",
) -> Iterator[Union[GctHeader, Tuple[str, List[str], np.ndarray]]]:
    """Stream a GCT file.

    The first item yielded is the :class:`GctHeader`; every later item is one
    data row ``(row_id, row_meta_values, values)`` with ``values`` a fresh
    float64 array of length ``n_cols``.  Memory use is one row.

    Parameters
    ----------
    na_values
        Cell texts read as NaN in the numeric block.
    strict_ids
        If true (default) duplicate row ids, column ids or metadata field
        names are an error, as the format requires unique identifiers.

    Raises
    ------
    MatrixFormatError
        Bad version line, dimension line, field counts, non-numeric cells,
        duplicate ids, or a row count different from the declared one (which
        is how a truncated file is detected - so exhaust the iterator before
        trusting what it produced).
    """
    with open_text(path, encoding) as handle:
        lines = _Lines(handle, path)
        header = _gct_header(lines, strict_ids)
        yield header
        yield from _gct_rows(lines, header, na_values, strict_ids)


def read_gct(
    path: PathLike,
    *,
    na_values: frozenset = DEFAULT_NA_VALUES,
    strict_ids: bool = True,
    encoding: str = "utf-8-sig",
) -> GctMatrix:
    """Read a whole GCT v1.2/v1.3 file into a :class:`GctMatrix`.

    The ``(n_rows, n_cols)`` output array is allocated once from the declared
    dimensions and filled row by row, so peak memory is the result plus one
    row.  Arguments and errors are those of :func:`iter_gct`.
    """
    it = iter_gct(path, na_values=na_values, strict_ids=strict_ids, encoding=encoding)
    header = next(it)
    assert isinstance(header, GctHeader)
    try:
        data = np.empty((header.n_rows, header.n_cols), dtype=np.float64, order="F")
    except (MemoryError, ValueError) as exc:
        raise MatrixFormatError(
            f"cannot allocate a {header.n_rows} x {header.n_cols} matrix ({exc}); "
            "is the dimensions line corrupt?",
            path,
            2,
        ) from exc
    row_ids: List[str] = []
    # Separate lists per field position, so duplicate field names (possible
    # only with strict_ids=False) cannot make two fields share one list; in
    # the returned dict the last duplicate wins.
    meta_cols: List[List[str]] = [[] for _ in header.row_meta_names]
    for i, item in enumerate(it):
        rid, meta, values = item  # type: ignore[misc]
        row_ids.append(rid)
        for col, v in zip(meta_cols, meta):
            col.append(v)
        data[i, :] = values
    row_meta = dict(zip(header.row_meta_names, meta_cols))
    return GctMatrix(header, row_ids, row_meta, data)


# --------------------------------------------------------------------------- #
# Delimited text
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class DelimitedHeader:
    """Header information of a delimited file.

    ``col_labels`` are the labels of the *data* columns (the row-label column
    is excluded) after duplicate handling; ``raw_col_labels`` are the same
    labels exactly as written.  ``corner`` is the header cell above the
    row-label column (``None`` when there is no row-label column or when the
    header is one field short, R ``write.table`` style).
    """

    delimiter: str
    col_labels: Tuple[str, ...]
    raw_col_labels: Tuple[str, ...]
    corner: Optional[str]
    has_row_labels: bool


@dataclass
class DelimitedMatrix:
    """A fully loaded delimited file, column-major.

    ``columns[j]`` is a 1-D array of length ``n_rows`` for data column ``j``:
    float64 for numeric columns (missing -> NaN), ``object`` (Python ``str``)
    for text columns.  ``row_labels`` is empty when the file has no row-label
    column.
    """

    header: DelimitedHeader
    row_labels: List[str]
    columns: List[np.ndarray]

    @property
    def col_labels(self) -> Tuple[str, ...]:
        return self.header.col_labels

    @property
    def n_rows(self) -> int:
        return len(self.columns[0]) if self.columns else len(self.row_labels)

    def as_array(self) -> np.ndarray:
        """Stack into one Fortran-ordered float64 ``(n_rows, n_cols)`` array.

        Raises ``TypeError`` if any column is non-numeric.
        """
        bad = [self.col_labels[j] for j, c in enumerate(self.columns) if c.dtype != np.float64]
        if bad:
            raise TypeError(f"non-numeric columns cannot be stacked: {bad[:5]}")
        out = np.empty((self.n_rows, len(self.columns)), dtype=np.float64, order="F")
        for j, c in enumerate(self.columns):
            out[:, j] = c
        return out


class _RecordLines:
    """Feeds physical lines to ``csv.reader`` while skipping comment and blank
    lines, but only *between* records - a quoted field spanning several lines
    is passed through untouched even if a continuation line starts with the
    comment prefix."""

    def __init__(self, lines: _Lines, comment: Optional[str], skip_blank: bool):
        self._lines = lines
        self._comment = comment
        self._skip_blank = skip_blank
        self.at_record_start = True
        self.record_line = 0

    def __iter__(self) -> "_RecordLines":
        return self

    def __next__(self) -> str:
        while True:
            line = next(self._lines)
            if self.at_record_start:
                if self._comment and line.startswith(self._comment):
                    continue
                if self._skip_blank and line.strip() == "":
                    continue
                self.at_record_start = False
                self.record_line = self._lines.line_no
            return line + "\n"


def _sniff_delimiter(path: PathLike, encoding: str, comment: Optional[str]) -> str:
    name = str(path).lower()
    if name.endswith(".gz"):
        name = name[:-3]
    if name.endswith(".csv"):
        return ","
    if name.endswith((".tsv", ".tab")):
        return "\t"
    with open_text(path, encoding) as handle:
        for line in _Lines(handle, path):
            if (comment and line.startswith(comment)) or line.strip() == "":
                continue
            counts = {d: line.count(d) for d in ("\t", ",", ";")}
            best = max(counts, key=lambda d: counts[d])
            if counts[best] == 0:
                raise MatrixFormatError(
                    "cannot detect the delimiter (no tab, comma or semicolon in the header line); "
                    "pass delimiter= explicitly",
                    path,
                    1,
                )
            return best
    raise MatrixFormatError("file is empty (no header line)", path)


def iter_delimited(
    path: PathLike,
    *,
    delimiter: Optional[str] = None,
    comment: Optional[str] = "#",
    row_labels: bool = True,
    duplicates: str = "suffix",
    quotechar: Optional[str] = "auto",
    ragged: str = "error",
    encoding: str = "utf-8-sig",
) -> Iterator[Union[DelimitedHeader, Tuple[int, Optional[str], List[str]]]]:
    """Stream a delimited text file one record at a time.

    The first item yielded is the :class:`DelimitedHeader`; each later item is
    ``(line_no, row_label, cells)`` where ``line_no`` is the 1-based physical
    line the record starts on, ``row_label`` is ``None`` when
    ``row_labels=False`` and ``cells`` are the raw (unparsed) strings of the
    data columns - always exactly ``len(header.col_labels)`` of them.

    Parameters
    ----------
    delimiter
        Field separator.  ``None`` = decide from the file name (``.csv`` ->
        comma, ``.tsv``/``.tab`` -> tab, before any ``.gz``), otherwise from
        whichever of tab/comma/semicolon is most frequent in the header line.
    comment
        Lines *starting* with this prefix are skipped wherever they occur
        (before the header or between records).  ``None`` disables.  Blank
        lines are always skipped.
    row_labels
        Whether the first column holds row labels.
    duplicates
        Policy for repeated column labels: ``"suffix"`` (default) renames
        ``a, a -> a, a.1``; ``"keep"`` leaves them; ``"error"`` raises.
    quotechar
        Quote character honoured CSV-style (doubling escapes, embedded
        delimiters and newlines).  ``"auto"`` = ``'"'`` for comma/semicolon
        files and no quoting for tab files, where stray quotes such as
        ``5'-UTR`` or ``12" disk`` are common data.  ``None`` = no quoting.
    ragged
        ``"error"`` (default): every record must have the header's width.
        ``"pad"``: short records are padded with empty cells and surplus
        cells are dropped *only if they are all empty* (trailing delimiters).
        A record with surplus non-empty cells is always an error.

    Header quirk handled: when ``row_labels=True`` and the header is exactly
    one field shorter than the first record (R ``write.table`` output), the
    header is taken to contain data-column labels only.

    Raises
    ------
    MatrixFormatError
        Empty file, undetectable delimiter, duplicate labels under
        ``duplicates="error"``, ragged records, undecodable text, corrupt or
        truncated gzip, an unterminated quoted field.
    """
    if duplicates not in ("suffix", "keep", "error"):
        raise ValueError(f"duplicates must be 'suffix', 'keep' or 'error', not {duplicates!r}")
    if ragged not in ("error", "pad"):
        raise ValueError(f"ragged must be 'error' or 'pad', not {ragged!r}")
    if comment == "":
        comment = None
    delim = delimiter if delimiter is not None else _sniff_delimiter(path, encoding, comment)
    if len(delim) != 1:
        raise ValueError(f"delimiter must be a single character, not {delim!r}")
    if quotechar == "auto":
        quotechar = None if delim == "\t" else '"'

    with open_text(path, encoding) as handle:
        lines = _Lines(handle, path)
        feeder = _RecordLines(lines, comment, skip_blank=True)
        if quotechar is None:
            reader = csv.reader(feeder, delimiter=delim, quoting=csv.QUOTE_NONE)
        else:
            reader = csv.reader(
                feeder, delimiter=delim, quotechar=quotechar, doublequote=True, strict=True
            )

        def next_record() -> Optional[List[str]]:
            feeder.at_record_start = True
            try:
                return next(reader)
            except StopIteration:
                return None
            except csv.Error as exc:
                raise MatrixFormatError(
                    f"CSV syntax error ({exc}); unterminated quote?", path, feeder.record_line
                ) from exc

        head = next_record()
        if head is None:
            raise MatrixFormatError("file is empty (no header line)", path)
        head_line = feeder.record_line
        first = next_record()
        first_line = feeder.record_line

        if not row_labels:
            corner: Optional[str] = None
            raw_labels = head
        elif first is not None and len(first) == len(head) + 1:
            corner, raw_labels = None, head  # R write.table style
        else:
            if not head:
                raise MatrixFormatError("header line has no fields", path, head_line)
            corner, raw_labels = head[0], head[1:]

        if duplicates == "error":
            _check_dupes_delim(raw_labels, path, head_line)
            labels = list(raw_labels)
        elif duplicates == "suffix":
            labels = _dedupe(raw_labels)
        else:
            labels = list(raw_labels)

        yield DelimitedHeader(delim, tuple(labels), tuple(raw_labels), corner, row_labels)

        n_data = len(labels)
        width = n_data + (1 if row_labels else 0)
        rec, rec_line = first, first_line
        while rec is not None:
            if len(rec) != width:
                if ragged == "pad" and len(rec) < width:
                    rec = rec + [""] * (width - len(rec))
                elif ragged == "pad" and not any(rec[width:]):
                    rec = rec[:width]
                else:
                    raise MatrixFormatError(
                        f"record has {len(rec)} fields but the header defines {width}"
                        + (" (pass ragged='pad' to pad short records)" if len(rec) < width else ""),
                        path,
                        rec_line,
                    )
            if row_labels:
                yield rec_line, rec[0], rec[1:]
            else:
                yield rec_line, None, rec
            rec = next_record()
            rec_line = feeder.record_line


def _check_dupes_delim(names: Sequence[str], path: object, line: int) -> None:
    seen: set = set()
    for n in names:
        if n in seen:
            raise MatrixFormatError(f"duplicate column label {n!r}", path, line)
        seen.add(n)


def read_delimited(
    path: PathLike,
    *,
    delimiter: Optional[str] = None,
    comment: Optional[str] = "#",
    row_labels: bool = True,
    duplicates: str = "suffix",
    dtype: str = "float",
    na_values: frozenset = DEFAULT_NA_VALUES,
    quotechar: Optional[str] = "auto",
    ragged: str = "error",
    encoding: str = "utf-8-sig",
) -> DelimitedMatrix:
    """Read a TSV/CSV matrix into column-major arrays plus labels.

    Parameters are those of :func:`iter_delimited`, plus:

    dtype
        ``"float"`` (default): every data column must be numeric; cells are
        parsed as they stream and accumulated in compact ``array('d')``
        buffers, so peak memory is ~8 bytes per cell.  A non-numeric cell is a
        :class:`MatrixFormatError` naming line, column and value.
        ``"auto"``: a column is float64 if all its non-missing cells parse as
        numbers and otherwise an ``object`` array of the original strings.
        Because a column's type is only known at the end, raw text is retained
        for the whole file - noticeably more memory than ``"float"``.
        ``"str"``: no parsing; every column is an ``object`` array.
    na_values
        Cell texts (whitespace-stripped) read as NaN in numeric columns.

    Returns
    -------
    DelimitedMatrix
        ``columns`` (one array per data column), ``row_labels`` and
        ``col_labels``.  A header-only file yields zero-length columns.
        Row labels are returned as written; duplicates among them are allowed.
    """
    if dtype not in ("float", "auto", "str"):
        raise ValueError(f"dtype must be 'float', 'auto' or 'str', not {dtype!r}")
    it = iter_delimited(
        path,
        delimiter=delimiter,
        comment=comment,
        row_labels=row_labels,
        duplicates=duplicates,
        quotechar=quotechar,
        ragged=ragged,
        encoding=encoding,
    )
    header = next(it)
    assert isinstance(header, DelimitedHeader)
    n = len(header.col_labels)
    labels: List[str] = []

    if dtype == "float":
        bufs = [array("d") for _ in range(n)]
        for line_no, label, cells in it:  # type: ignore[misc]
            try:
                for buf, cell in zip(bufs, cells):
                    buf.append(_parse_float(cell, na_values))
            except ValueError:
                j = _first_bad_cell(cells, na_values)
                raise MatrixFormatError(
                    f"non-numeric value {cells[j]!r} in column {header.col_labels[j]!r}"
                    + (f", row {label!r}" if label is not None else "")
                    + " (use dtype='auto' for mixed text/numeric files)",
                    path,
                    line_no,
                ) from None
            if label is not None:
                labels.append(label)
        columns = [np.frombuffer(b, dtype=np.float64).copy() if len(b) else np.empty(0) for b in bufs]
        return DelimitedMatrix(header, labels, columns)

    raw: List[List[str]] = [[] for _ in range(n)]
    for _line_no, label, cells in it:  # type: ignore[misc]
        for col, cell in zip(raw, cells):
            col.append(cell)
        if label is not None:
            labels.append(label)
    columns = []
    for col in raw:
        arr: Optional[np.ndarray] = None
        if dtype == "auto":
            try:
                arr = np.array([_parse_float(c, na_values) for c in col], dtype=np.float64)
            except ValueError:
                arr = None
        if arr is None:
            arr = np.empty(len(col), dtype=object)
            arr[:] = col
        columns.append(arr)
    return DelimitedMatrix(header, labels, columns)
