"""excel_writer 模块测试。"""

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from csv_analyzer.export.excel_writer import export_analysis_workbook


def test_export_analysis_workbook_sheets(tmp_path: Path):
    cleaned = pd.DataFrame({"x": [1, 2], "y": ["a", "b"]})
    report = {"原始行数": 2, "清洗后行数": 2}
    summary = {"缺失统计": pd.DataFrame({"列名": ["x"], "缺失数": [0]})}
    out = tmp_path / "out.xlsx"
    result = export_analysis_workbook(cleaned, report, summary, out)
    assert result == out
    wb = load_workbook(out)
    assert wb.sheetnames == ["清洗报告", "统计摘要", "清洗后数据"]
