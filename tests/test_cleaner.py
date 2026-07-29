"""cleaner 模块测试。"""

import pandas as pd

from csv_analyzer.cleaning.cleaner import clean_dataframe


def test_clean_removes_duplicates_and_fills():
    df = pd.DataFrame(
        {
            "name": ["A", "A", "B"],
            "score": [1.0, 1.0, None],
            "flag": ["TRUE", "TRUE", "FALSE"],
        }
    )
    cleaned, report = clean_dataframe(df)
    assert len(cleaned) == 2
    assert report["删除重复行数"] == 1
    assert "_outlier_flag" in cleaned.columns
    assert cleaned["score"].isna().sum() == 0


def test_clean_boolean_normalization():
    df = pd.DataFrame({"ok": ["TRUE", "false", "True"]})
    cleaned, _ = clean_dataframe(df)
    assert cleaned["ok"].tolist() == [True, False, True]
