"""Tests for matio: GCT 1.2/1.3 and the tolerant delimited reader."""
from __future__ import annotations

import gzip
from pathlib import Path

import numpy as np
import pytest

import matio
from matio import MatrixFormatError, iter_delimited, iter_gct, read_delimited, read_gct

GCT12 = (
    "#1.2\n"
    "3\t2\n"
    "Name\tDescription\tS1\tS2\n"
    "g1\tfirst gene\t1.5\t2\n"
    "g2\t\t-3e2\tNA\n"
    "g3\tna\t\t7\n"
)

GCT13 = (
    "#1.3\n"
    "2\t3\t2\t2\n"
    "id\tsymbol\tchr\tc1\tc2\tc3\n"
    "dose\tna\tna\t10\t20\t30\n"
    "cell\tna\tna\tA\tB\tA\n"
    "r1\tTP53\t17\t1\t2\t3\n"
    "r2\tMYC\t8\t4\tnan\t6\n"
)


def write(tmp_path: Path, name: str, text, *, gz: bool = False, raw: bytes = b"") -> Path:
    p = tmp_path / name
    data = raw if raw else text.encode("utf-8")
    p.write_bytes(gzip.compress(data) if gz else data)
    return p


# -------------------------------------------------------------------- GCT --


def test_gct12(tmp_path):
    m = read_gct(write(tmp_path, "a.gct", GCT12))
    assert m.header.version == "1.2" and m.shape == (3, 2)
    assert m.col_ids == ("S1", "S2") and m.row_ids == ["g1", "g2", "g3"]
    assert m.row_meta == {"Description": ["first gene", "", "na"]}
    assert m.header.col_meta == {}
    np.testing.assert_array_equal(m.data, [[1.5, 2], [-300, np.nan], [np.nan, 7]])
    assert m.data.flags.f_contiguous and m.data.dtype == np.float64


def test_gct13_with_metadata(tmp_path):
    m = read_gct(write(tmp_path, "a.gct", GCT13))
    h = m.header
    assert (h.version, h.n_rows, h.n_cols) == ("1.3", 2, 3)
    assert h.row_meta_names == ("symbol", "chr") and h.col_ids == ("c1", "c2", "c3")
    assert h.col_meta == {"dose": ("10", "20", "30"), "cell": ("A", "B", "A")}
    assert m.row_meta == {"symbol": ["TP53", "MYC"], "chr": ["17", "8"]}
    np.testing.assert_array_equal(m.data, [[1, 2, 3], [4, np.nan, 6]])


def test_gct_gzip_bom_crlf_and_padded_header(tmp_path):
    text = GCT12.replace("#1.2\n", "#1.2\t\t\t\r\n").replace("3\t2\n", "3\t2\t\t\r", 1)
    text = text.replace("g1\tfirst gene\t1.5\t2\n", "g1\tfirst gene\t1.5\t2\r\n") + "\n\n"
    p = write(tmp_path, "a.gct", "", gz=True, raw=b"\xef\xbb\xbf" + text.encode())
    np.testing.assert_array_equal(read_gct(p).data, read_gct(write(tmp_path, "b.gct", GCT12)).data)


def test_iter_gct_streams_header_then_rows(tmp_path):
    it = iter_gct(write(tmp_path, "a.gct", GCT13))
    header = next(it)
    assert isinstance(header, matio.GctHeader)
    rid, meta, vals = next(it)
    assert (rid, meta) == ("r1", ["TP53", "17"]) and vals.tolist() == [1.0, 2.0, 3.0]
    assert len(list(it)) == 1


@pytest.mark.parametrize(
    "text, pattern, line",
    [
        ("", "missing version line.*empty", 1),
        ("Name\tDescription\tS1\n", "line 1 must be '#1.2' or '#1.3'", 1),
        ("#1.4\n1\t1\n", "line 1 must be", 1),
        ("#1.2\n", "missing dimensions line", 2),
        ("#1.2\n3\n", "must have 2 integers", 2),
        ("#1.3\n3\t2\n", "must have 4 integers", 2),
        ("#1.2\nthree\t2\n", "non-integer", 2),
        ("#1.2\n-1\t2\n", "negative dimension", 2),
        ("#1.2\n3\t2\n", "missing column header line", 3),
        (GCT12.replace("\tS2\n", "\n"), "header line has 3 .* implies 4", 3),
        (GCT12.replace("S1\tS2", "S1\tS1"), "duplicate column id 'S1'", 3),
        (GCT12.replace("g2\t\t", "g1\t\t"), "duplicate row id 'g1'", 5),
        (GCT12.replace("-3e2\tNA", "-3e2"), "data row 2 has 3 .*expected 4", 5),
        (GCT12.replace("-3e2", "abc"), "non-numeric value 'abc' in row 'g2', column 'S1'", 5),
        (GCT12.replace("1.5", "1_5"), "non-numeric value '1_5'", 4),
        (GCT12.replace("g3\tna\t\t7\n", ""), "ends after 2 data rows but line 2 declares 3", 5),
        (GCT12 + "g4\t\t1\t2\n", "more data rows than the 3 declared", 7),
        (GCT12.replace("g2\t", "\ng2\t"), "blank line inside the data block", 5),
        (GCT13.replace("cell\tna\tna\tA\tB\tA\n", ""), "ends after 1 data rows but line 2 declares 2", 6),
        (GCT13.replace("2\t3\t2\t2", "2\t3\t2\t1"), "non-numeric value 'A' in row 'cell', column 'c1'", 5),
        (GCT13.replace("cell\tna\tna\tA\tB\tA\n", "dose\tna\tna\tA\tB\tA\n"), "duplicate column-metadata", 5),
        (GCT13.replace("r2\tMYC\t8\t4\tnan\t6\n", ""), "ends after 1 data rows", 6),
    ],
)
def test_malformed_gct(tmp_path, text, pattern, line):
    p = write(tmp_path, "bad.gct", text)
    with pytest.raises(MatrixFormatError, match=pattern) as ei:
        read_gct(p)
    assert ei.value.line == line and str(p) in str(ei.value)


def test_gct_truncated_gzip_fails_loudly(tmp_path):
    body = GCT12.replace("3\t2\n", "3000\t2\n", 1) + "".join(f"x{i}\t\t{i}\t{i*0.37}\n" for i in range(2997))
    blob = gzip.compress(body.encode())
    p = tmp_path / "t.gct.gz"
    p.write_bytes(blob[: len(blob) // 2])
    with pytest.raises(MatrixFormatError, match="truncated or corrupt|ends after"):
        read_gct(p)


def test_gct_binary_garbage(tmp_path):
    p = tmp_path / "x.gct"
    p.write_bytes(b"#1.2\n1\t1\nName\tDescription\tS\xff\xfe\n")
    with pytest.raises(MatrixFormatError, match="not valid utf-8"):
        read_gct(p)


def test_gct_duplicates_allowed_when_not_strict(tmp_path):
    p = write(tmp_path, "a.gct", GCT12.replace("g2\t\t", "g1\t\t"))
    assert read_gct(p, strict_ids=False).row_ids == ["g1", "g1", "g3"]


def test_gct_na_values_configurable(tmp_path):
    p = write(tmp_path, "a.gct", GCT12.replace("1.5", "-666"))
    assert read_gct(p).data[0, 0] == -666
    assert np.isnan(read_gct(p, na_values=matio.DEFAULT_NA_VALUES | {"-666"}).data[0, 0])


# -------------------------------------------------------------- delimited --


def test_gzipped_tsv_with_duplicate_headers(tmp_path):
    text = "gene\tS1\tS2\tS1\tS1.1\tS1\n" "a\t1\t2\t3\t4\t5\n" "b\t6\t7\t8\t9\t10\n"
    p = write(tmp_path, "m.tsv.gz", text, gz=True)
    m = read_delimited(p)
    assert m.header.delimiter == "\t" and m.header.corner == "gene"
    assert m.header.raw_col_labels == ("S1", "S2", "S1", "S1.1", "S1")
    assert m.col_labels == ("S1", "S2", "S1.2", "S1.1", "S1.3")  # unique, no collision with literal S1.1
    assert len(set(m.col_labels)) == 5
    assert m.row_labels == ["a", "b"]
    assert [c.tolist() for c in m.columns] == [[1, 6], [2, 7], [3, 8], [4, 9], [5, 10]]
    assert all(c.dtype == np.float64 and c.ndim == 1 for c in m.columns)
    np.testing.assert_array_equal(m.as_array(), [[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]])
    assert m.as_array().flags.f_contiguous

    assert read_delimited(p, duplicates="keep").col_labels == ("S1", "S2", "S1", "S1.1", "S1")
    with pytest.raises(MatrixFormatError, match="duplicate column label 'S1'"):
        read_delimited(p, duplicates="error")


def test_gzip_detected_by_content_not_name(tmp_path):
    p = write(tmp_path, "looks_plain.tsv", "id\tx\nr\t1\n", gz=True)
    assert read_delimited(p).columns[0].tolist() == [1.0]
    q = write(tmp_path, "looks_gz.tsv.gz", "id\tx\nr\t1\n")
    assert read_delimited(q).columns[0].tolist() == [1.0]


def test_bom_mixed_line_endings_comments_blank_lines(tmp_path):
    raw = (b"\xef\xbb\xbf# produced by tool\r\n" b"id,x,y\r\n" b"r1,1,2\n" b"# mid-file comment\n"
           b"\r\n" b"r2,3,4\r" b"r3,5,NA\r\n" b"\n")
    m = read_delimited(write(tmp_path, "m.csv", "", raw=raw))
    assert m.header.corner == "id" and m.col_labels == ("x", "y")
    assert m.row_labels == ["r1", "r2", "r3"]
    assert m.columns[0].tolist() == [1, 3, 5]
    assert m.columns[1][:2].tolist() == [2, 4] and np.isnan(m.columns[1][2])


def test_comment_prefix_configurable(tmp_path):
    text = "%% meta\nid\t#reads\tx\nr1\t1\t2\n#r2\t3\t4\n"
    p = write(tmp_path, "m.tsv", text)
    m = read_delimited(p, comment="%%")
    assert m.col_labels == ("#reads", "x") and m.row_labels == ["r1", "#r2"]
    with pytest.raises(MatrixFormatError):  # comment=None: '%% meta' becomes the header
        read_delimited(p, comment=None)
    assert read_delimited(write(tmp_path, "n.tsv", "id\tx\n#r\t1\n"), comment=None).row_labels == ["#r"]


def test_csv_quoting_and_tsv_literal_quotes(tmp_path):
    csv_text = 'id,"a,b","say ""hi"""\n"row, one",1,2\n"multi\n#line",3,4\n'
    m = read_delimited(write(tmp_path, "q.csv", csv_text))
    assert m.col_labels == ("a,b", 'say "hi"') and m.row_labels == ["row, one", "multi\n#line"]
    tsv = "id\t5'-UTR\t12\" disk\n\"q\tx\ty\n"
    t = read_delimited(write(tmp_path, "q.tsv", tsv), dtype="str")
    assert t.col_labels == ("5'-UTR", '12" disk') and t.row_labels == ['"q']
    with pytest.raises(MatrixFormatError, match="CSV syntax error"):
        read_delimited(write(tmp_path, "bad.csv", 'id,x\n"unterminated,1\n'))


def test_dtype_auto_and_str(tmp_path):
    p = write(tmp_path, "m.tsv", "id\tn\tname\tcode\nr1\t1\tfoo\t007\nr2\t\tbar\t8\n")
    with pytest.raises(MatrixFormatError, match="non-numeric value 'foo' in column 'name', row 'r1'") as ei:
        read_delimited(p)
    assert ei.value.line == 2
    m = read_delimited(p, dtype="auto")
    assert m.columns[0].dtype == np.float64 and np.isnan(m.columns[0][1])
    assert m.columns[1].dtype == object and m.columns[1].tolist() == ["foo", "bar"]
    assert m.columns[2].tolist() == [7.0, 8.0]
    assert read_delimited(p, dtype="str").columns[2].tolist() == ["007", "8"]
    with pytest.raises(TypeError):
        m.as_array()


def test_ragged_rows(tmp_path):
    p = write(tmp_path, "m.tsv", "id\tx\ty\nr1\t1\t2\nr2\t3\nr3\t5\t6\t\t\n")
    with pytest.raises(MatrixFormatError, match="record has 2 fields but the header defines 3") as ei:
        read_delimited(p)
    assert ei.value.line == 3
    m = read_delimited(p, ragged="pad")
    assert m.columns[1][0] == 2 and np.isnan(m.columns[1][1]) and m.columns[1][2] == 6
    q = write(tmp_path, "n.tsv", "id\tx\nr1\t1\t2\t3\n")
    with pytest.raises(MatrixFormatError, match="record has 4 fields"):
        read_delimited(q, ragged="pad")  # surplus non-empty cells are never dropped


def test_r_style_short_header_and_no_row_labels(tmp_path):
    m = read_delimited(write(tmp_path, "r.tsv", "x\ty\nr1\t1\t2\nr2\t3\t4\n"))
    assert m.header.corner is None and m.col_labels == ("x", "y") and m.row_labels == ["r1", "r2"]
    n = read_delimited(write(tmp_path, "n.csv", "x,y\n1,2\n3,4\n"), row_labels=False)
    assert n.row_labels == [] and n.col_labels == ("x", "y") and n.n_rows == 2
    assert n.columns[1].tolist() == [2, 4]


def test_empty_and_header_only(tmp_path):
    for name, text in [("e.tsv", ""), ("c.tsv", "# only a comment\n\n")]:
        with pytest.raises(MatrixFormatError, match="empty"):
            read_delimited(write(tmp_path, name, text))
    m = read_delimited(write(tmp_path, "h.tsv", "id\tx\ty\n"))
    assert m.col_labels == ("x", "y") and m.n_rows == 0 and [len(c) for c in m.columns] == [0, 0]
    assert m.as_array().shape == (0, 2)


def test_delimiter_sniffing(tmp_path):
    assert read_delimited(write(tmp_path, "a.txt", "id;x\nr;1\n")).header.delimiter == ";"
    assert read_delimited(write(tmp_path, "b.dat", "id\tx,y\nr\t1\n")).col_labels == ("x,y",)
    with pytest.raises(MatrixFormatError, match="cannot detect the delimiter"):
        read_delimited(write(tmp_path, "c.txt", "justonecolumn\n1\n"))
    assert read_delimited(write(tmp_path, "d.txt", "id x\nr 1\n"), delimiter=" ").columns[0].tolist() == [1.0]


def test_truncated_gzip_and_bad_encoding_fail_loudly(tmp_path):
    body = "id\tx\ty\n" + "".join(f"r{i}\t{i}\t{i * 0.123456}\n" for i in range(5000))
    blob = gzip.compress(body.encode())
    p = tmp_path / "t.tsv.gz"
    p.write_bytes(blob[: len(blob) // 2])
    with pytest.raises(MatrixFormatError, match="truncated or corrupt"):
        read_delimited(p)
    q = tmp_path / "latin.tsv"
    q.write_bytes("id\tx\nr\xe9sum\xe9\t1\n".encode("latin-1"))
    with pytest.raises(MatrixFormatError, match="not valid utf-8"):
        read_delimited(q)
    assert read_delimited(q, encoding="latin-1").row_labels == ["résumé"]
    u = tmp_path / "u16.tsv"
    u.write_bytes("id\tx\nr\t1\n".encode("utf-16"))
    with pytest.raises(MatrixFormatError):
        read_delimited(u)


def test_iter_delimited_streams(tmp_path):
    p = write(tmp_path, "m.tsv", "id\tx\n# c\nr1\t1\nr2\t2\n")
    it = iter_delimited(p)
    assert next(it).col_labels == ("x",)
    assert list(it) == [(3, "r1", ["1"]), (4, "r2", ["2"])]


def test_bad_arguments(tmp_path):
    p = write(tmp_path, "m.tsv", "id\tx\nr\t1\n")
    for kw in ({"duplicates": "x"}, {"ragged": "x"}, {"dtype": "x"}, {"delimiter": "ab"}):
        with pytest.raises(ValueError):
            read_delimited(p, **kw)
    with pytest.raises(FileNotFoundError):
        read_delimited(tmp_path / "nope.tsv")
