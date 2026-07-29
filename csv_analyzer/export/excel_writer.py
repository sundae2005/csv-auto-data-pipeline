"""多 Sheet Excel 分析报告导出。"""

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from csv_analyzer.config import MAX_ROWS_EXCEL

logger = logging.getLogger(__name__)


def _cleaning_report_to_frame(cleaning_report: dict[str, Any]) -> pd.DataFrame:
    """将清洗报告字典转为两列 DataFrame。"""
    rows = []
    for key, value in cleaning_report.items():
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value) if value else "（无）"
        rows.append({"项目": key, "值": value})
    return pd.DataFrame(rows)


def export_analysis_workbook(
    cleaned_df: pd.DataFrame,
    cleaning_report: dict[str, Any],
    summary_tables: dict[str, pd.DataFrame],
    output_path: Path,
) -> Path | None:
    """导出含清洗报告、统计摘要、清洗后数据的 Excel。

    Args:
        cleaned_df: 清洗后的完整数据。
        cleaning_report: 清洗过程指标字典。
        summary_tables: compute_summary 返回的统计表集合。
        output_path: 目标 .xlsx 路径。

    Returns:
        成功时返回 output_path；失败返回 None。
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data_to_export = cleaned_df
    if MAX_ROWS_EXCEL is not None and len(cleaned_df) > MAX_ROWS_EXCEL:
        data_to_export = cleaned_df.head(MAX_ROWS_EXCEL)
        logger.warning(
            "清洗后数据超过 MAX_ROWS_EXCEL=%s，仅导出前 %d 行",
            MAX_ROWS_EXCEL,
            MAX_ROWS_EXCEL,
        )

    try:
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            _cleaning_report_to_frame(cleaning_report).to_excel(
                writer, sheet_name="清洗报告", index=False
            )

            summary_sheet_rows: list[pd.DataFrame] = []
            for table_name, table_df in summary_tables.items():
                header = pd.DataFrame({f"【{table_name}】": [""]})
                summary_sheet_rows.append(header)
                summary_sheet_rows.append(table_df)
                summary_sheet_rows.append(pd.DataFrame({"": [""]}))

            if summary_sheet_rows:
                summary_combined = pd.concat(summary_sheet_rows, ignore_index=True)
            else:
                summary_combined = pd.DataFrame({"提示": ["无统计表"]})
            summary_combined.to_excel(writer, sheet_name="统计摘要", index=False)

            data_to_export.to_excel(writer, sheet_name="清洗后数据", index=False)

    except OSError as io_error:
        logger.error("写入 Excel 失败：%s — %s", output_path, io_error)
        return None
    except Exception as export_error:
        logger.error("导出 Excel 时发生错误：%s", export_error)
        return None

    logger.info("已导出 Excel：%s", output_path.resolve())
    return output_path
