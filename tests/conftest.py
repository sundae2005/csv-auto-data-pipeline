"""pytest 公共 fixture。"""

from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture
def sample_csv_content() -> str:
    """含重复行、缺失、TRUE/FALSE 的迷你 CSV 文本。"""
    return (
        "name,score,active,month\n"
        "Alice,10,TRUE,Jan\n"
        "Bob,,FALSE,Feb\n"
        "Alice,10,TRUE,Jan\n"
        "Charlie,99,true,Jan\n"
        "Delta,5,FALSE,\n"
    )


@pytest.fixture
def sample_csv_file(tmp_path: Path, sample_csv_content: str) -> Path:
    """在临时目录写入 sample CSV 并返回路径。"""
    csv_path = tmp_path / "sample.csv"
    csv_path.write_text(sample_csv_content, encoding="utf-8")
    return csv_path


@pytest.fixture
def sample_dataframe() -> pd.DataFrame:
    """与 sample_csv 结构类似的 DataFrame。"""
    return pd.DataFrame(
        {
            "name": ["Alice", "Bob", "Charlie"],
            "score": [10.0, None, 99.0],
            "active": ["TRUE", "FALSE", "true"],
            "month": ["Jan", "Feb", "Jan"],
        }
    )
