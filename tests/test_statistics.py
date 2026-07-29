"""statistics 模块测试。"""

import pandas as pd

from csv_analyzer.analysis.statistics import compute_summary


def test_compute_summary_keys():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "x"]})
    tables = compute_summary(df)
    assert "缺失统计" in tables
    assert "数值describe" in tables
    assert "分类频数Top" in tables
    assert len(tables["缺失统计"]) == 2
