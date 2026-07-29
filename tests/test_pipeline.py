"""pipeline 端到端测试。"""

from pathlib import Path

from csv_analyzer.pipeline import process_one_csv, run_batch


def test_process_one_csv_end_to_end(tmp_path: Path, sample_csv_content: str):
    csv_path = tmp_path / "data.csv"
    csv_path.write_text(sample_csv_content, encoding="utf-8")
    plots = tmp_path / "plots"
    reports = tmp_path / "reports"
    assert process_one_csv(csv_path, plots, reports) is True
    assert list(plots.glob("*.png"))
    assert (reports / "data_报告.xlsx").is_file()


def test_run_batch_counts(tmp_path: Path, sample_csv_content: str):
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    (raw_dir / "one.csv").write_text(sample_csv_content, encoding="utf-8")
    out = tmp_path / "out"
    stats = run_batch(raw_dir, out)
    assert stats["total"] == 1
    assert stats["success"] == 1
    assert stats["failed"] == 0
