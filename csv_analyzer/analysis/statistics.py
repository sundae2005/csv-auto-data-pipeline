"""描述性统计与缺失率、分类频数。"""

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def compute_summary(data_frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """计算数值 describe、缺失率表、低基数分类频数表。

    Args:
        data_frame: 清洗后的 DataFrame。

    Returns:
        键为表名、值为 DataFrame 的字典，便于写入 Excel。
    """
    numeric_cols = data_frame.select_dtypes(include=[np.number]).columns.tolist()
    non_numeric_cols = [c for c in data_frame.columns if c not in numeric_cols]

    summary_tables: dict[str, pd.DataFrame] = {}

    row_count = len(data_frame)
    missing_rows = []
    for col_name in data_frame.columns:
        missing_count = int(data_frame[col_name].isna().sum())
        missing_rows.append(
            {
                "列名": col_name,
                "缺失数": missing_count,
                "缺失率": round(missing_count / row_count, 4) if row_count else 0.0,
                "dtype": str(data_frame[col_name].dtype),
            }
        )
    summary_tables["缺失统计"] = pd.DataFrame(missing_rows)

    if numeric_cols:
        describe_df = data_frame[numeric_cols].describe().T.reset_index()
        describe_df.rename(columns={"index": "列名"}, inplace=True)
        summary_tables["数值describe"] = describe_df

        if len(numeric_cols) >= 2:
            corr_df = data_frame[numeric_cols].corr().reset_index()
            corr_df.rename(columns={"index": "列名"}, inplace=True)
            summary_tables["数值相关矩阵"] = corr_df
    else:
        summary_tables["数值describe"] = pd.DataFrame({"提示": ["无数值列"]})

    freq_frames: list[pd.DataFrame] = []
    for col_name in non_numeric_cols:
        if col_name == "_outlier_flag":
            continue
        n_unique = data_frame[col_name].nunique(dropna=False)
        if n_unique <= 50:
            vc = data_frame[col_name].value_counts(dropna=False).head(20)
            part = vc.reset_index()
            part.columns = ["取值", "计数"]
            part.insert(0, "列名", col_name)
            freq_frames.append(part)

    if freq_frames:
        summary_tables["分类频数Top"] = pd.concat(freq_frames, ignore_index=True)
    else:
        summary_tables["分类频数Top"] = pd.DataFrame({"提示": ["无适用分类频数"]})

    logger.info("统计摘要已生成：数值列 %d 个", len(numeric_cols))
    return summary_tables
