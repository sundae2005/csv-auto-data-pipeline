"""批量 CSV 分析流水线。"""

import logging
from pathlib import Path

from csv_analyzer.analysis.statistics import compute_summary
from csv_analyzer.cleaning.cleaner import clean_dataframe
from csv_analyzer.config import DEFAULT_PLOTS_DIR, DEFAULT_REPORTS_DIR
from csv_analyzer.export.excel_writer import export_analysis_workbook
from csv_analyzer.io.loader import list_csv_files, load_csv
from csv_analyzer.visualization.charts import generate_charts_for_file

logger = logging.getLogger(__name__)


def process_one_csv(
    csv_path: Path,
    plots_dir: Path,
    reports_dir: Path,
) -> bool:
    """处理单个 CSV：加载、清洗、统计、可视化、导出。

    Args:
        csv_path: CSV 文件路径。
        plots_dir: 图表输出目录。
        reports_dir: Excel 报告输出目录。

    Returns:
        成功 True，失败 False（已记录日志，不抛出）。
    """
    csv_path = Path(csv_path)
    logger.info("开始处理：%s", csv_path.name)

    raw_df = load_csv(csv_path)
    if raw_df is None:
        return False

    cleaned_df, cleaning_report = clean_dataframe(raw_df)
    summary_tables = compute_summary(cleaned_df)

    file_stem = csv_path.stem
    generate_charts_for_file(cleaned_df, file_stem, plots_dir)

    report_path = reports_dir / f"{file_stem}_报告.xlsx"
    export_result = export_analysis_workbook(
        cleaned_df, cleaning_report, summary_tables, report_path
    )
    if export_result is None:
        return False

    logger.info("完成处理：%s", csv_path.name)
    return True


def run_batch(
    input_dir: Path | str,
    output_dir: Path | str | None = None,
) -> dict[str, int]:
    """扫描 input_dir 下所有 CSV 并逐个执行分析流水线。

    Args:
        input_dir: 存放 CSV 的文件夹。
        output_dir: 输出根目录；默认为项目 output/，其下 plots 与 reports。

    Returns:
        含 total、success、failed 计数的字典。
    """
    input_dir = Path(input_dir)
    if output_dir is None:
        plots_dir = DEFAULT_PLOTS_DIR
        reports_dir = DEFAULT_REPORTS_DIR
    else:
        output_root = Path(output_dir)
        plots_dir = output_root / "plots"
        reports_dir = output_root / "reports"

    plots_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    csv_files = list_csv_files(input_dir)
    stats = {"total": len(csv_files), "success": 0, "failed": 0}

    if not csv_files:
        logger.warning("未找到可处理的 CSV 文件：%s", input_dir.resolve())
        return stats

    for csv_path in csv_files:
        try:
            ok = process_one_csv(csv_path, plots_dir, reports_dir)
        except Exception as pipeline_error:
            logger.exception("处理 %s 时发生未捕获异常：%s", csv_path.name, pipeline_error)
            ok = False
        if ok:
            stats["success"] += 1
        else:
            stats["failed"] += 1

    logger.info(
        "批量处理结束：共 %d，成功 %d，失败 %d",
        stats["total"],
        stats["success"],
        stats["failed"],
    )
    return stats
