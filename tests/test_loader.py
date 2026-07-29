"""loader 模块测试。"""

from pathlib import Path

from csv_analyzer.io.loader import list_csv_files, load_csv


def test_load_csv_success(sample_csv_file: Path):
    df = load_csv(sample_csv_file)
    assert df is not None
    assert len(df) == 4
    assert list(df.columns) == ["name", "score", "active", "month"]


def test_load_csv_missing_file(tmp_path: Path):
    missing = tmp_path / "no_file.csv"
    assert load_csv(missing) is None


def test_load_csv_directory_not_file(tmp_path: Path):
    assert load_csv(tmp_path) is None


def test_list_csv_files_sorted(tmp_path: Path, sample_csv_content: str):
    (tmp_path / "b.csv").write_text(sample_csv_content, encoding="utf-8")
    (tmp_path / "a.csv").write_text(sample_csv_content, encoding="utf-8")
    (tmp_path / "note.txt").write_text("x", encoding="utf-8")
    files = list_csv_files(tmp_path)
    assert [p.name for p in files] == ["a.csv", "b.csv"]


def test_list_csv_files_missing_dir():
    assert list_csv_files(Path("/nonexistent/path/xyz")) == []
