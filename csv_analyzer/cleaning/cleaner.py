"""DataFrame 清洗与报告生成。"""

import logging
from typing import Any

import numpy as np
import pandas as pd

from csv_analyzer.config import CATEGORICAL_FILL_VALUE, IQR_MULTIPLIER

logger = logging.getLogger(__name__)

_BOOL_TRUE = frozenset({"true", "1", "yes", "y", "t"})
_BOOL_FALSE = frozenset({"false", "0", "no", "n", "f"})


def _normalize_boolean_like(series: pd.Series) -> pd.Series:
    """将 TRUE/FALSE 等字符串映射为布尔值，无法识别则保留原值。"""
    if series.dtype != object and not pd.api.types.is_string_dtype(series):
        return series

    def map_cell(value: Any) -> Any:
        if pd.isna(value):
            return value
        text = str(value).strip().lower()
        if text in _BOOL_TRUE:
            return True
        if text in _BOOL_FALSE:
            return False
        return value

    return series.map(map_cell)


def _mark_numeric_outliers(data_frame: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """对数值列用 IQR 标记异常行（任意数值列为异常则 flag=1）。"""
    numeric_cols = data_frame.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        data_frame = data_frame.copy()
        data_frame["_outlier_flag"] = 0
        return data_frame, 0

    outlier_mask = pd.Series(False, index=data_frame.index)
    for col_name in numeric_cols:
        col_series = data_frame[col_name]
        q1 = col_series.quantile(0.25)
        q3 = col_series.quantile(0.75)
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            continue
        lower = q1 - IQR_MULTIPLIER * iqr
        upper = q3 + IQR_MULTIPLIER * iqr
        outlier_mask |= (col_series < lower) | (col_series > upper)

    result = data_frame.copy()
    result["_outlier_flag"] = outlier_mask.astype(int)
    return result, int(outlier_mask.sum())


def clean_dataframe(data_frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """清洗 DataFrame 并返回清洗结果与报告字典。

    步骤：空字符串转缺失、布尔样式归一、去重、分类/数值缺失填充、IQR 异常标记。

    Args:
        data_frame: 原始 DataFrame。

    Returns:
        (cleaned_df, cleaning_report) 元组。
    """
    original_row_count = len(data_frame)
    cleaned = data_frame.copy()

    # 空字符串视为缺失
    cleaned = cleaned.replace(r"^\s*$", np.nan, regex=True)

    bool_like_cols: list[str] = []
    for col_name in cleaned.columns:
        sample = cleaned[col_name].dropna().astype(str).str.strip().str.upper()
        if len(sample) == 0:
            continue
        unique_upper = set(sample.unique())
        if unique_upper <= {"TRUE", "FALSE"} or unique_upper <= {"True", "False"}:
            bool_like_cols.append(col_name)
            cleaned[col_name] = _normalize_boolean_like(cleaned[col_name])

    duplicate_count = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates()

    numeric_cols = cleaned.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = [
        c for c in cleaned.columns if c not in numeric_cols and c != "_outlier_flag"
    ]

    numeric_fill_count = 0
    for col_name in numeric_cols:
        missing_before = cleaned[col_name].isna().sum()
        if missing_before > 0:
            median_value = cleaned[col_name].median()
            cleaned[col_name] = cleaned[col_name].fillna(median_value)
            numeric_fill_count += int(missing_before)

    categorical_fill_count = 0
    for col_name in categorical_cols:
        missing_before = cleaned[col_name].isna().sum()
        if missing_before > 0:
            cleaned[col_name] = cleaned[col_name].fillna(CATEGORICAL_FILL_VALUE)
            categorical_fill_count += int(missing_before)

    cleaned, outlier_row_count = _mark_numeric_outliers(cleaned)

    cleaning_report: dict[str, Any] = {
        "原始行数": original_row_count,
        "删除重复行数": duplicate_count,
        "清洗后行数": len(cleaned),
        "布尔列归一化": bool_like_cols,
        "数值列缺失填充次数": numeric_fill_count,
        "分类列缺失填充次数": categorical_fill_count,
        "IQR异常标记行数": outlier_row_count,
    }

    logger.info(
        "清洗完成：%d -> %d 行，去重 %d 行，异常标记 %d 行",
        original_row_count,
        len(cleaned),
        duplicate_count,
        outlier_row_count,
    )
    return cleaned, cleaning_report
