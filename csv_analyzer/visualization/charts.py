"""基于 matplotlib 的自动可视化。"""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from csv_analyzer.config import (
    CATEGORICAL_BAR_TOP_N,
    CATEGORICAL_MAX_CARDINALITY,
    CHART_DPI,
    CHART_FIGSIZE,
    CORRELATION_MAX_COLUMNS,
)

logger = logging.getLogger(__name__)

# 图表标题等使用常见中文字体（Windows）；无字体时 matplotlib 会回退
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _safe_stem(file_stem: str) -> str:
    """将文件名 stem 转为适合作为文件前缀的安全字符串。"""
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in file_stem)


def generate_charts_for_file(
    data_frame: pd.DataFrame,
    file_stem: str,
    plots_dir: Path,
) -> list[Path]:
    """按列类型生成直方图、分类柱状图与相关热力图。

    Args:
        data_frame: 清洗后的数据。
        file_stem: 源 CSV 文件名（不含扩展名）。
        plots_dir: PNG 输出目录。

    Returns:
        已保存的图表文件路径列表。
    """
    plots_dir = Path(plots_dir)
    plots_dir.mkdir(parents=True, exist_ok=True)
    prefix = _safe_stem(file_stem)
    saved_paths: list[Path] = []

    numeric_cols = data_frame.select_dtypes(include=[np.number]).columns.tolist()
    numeric_cols = [c for c in numeric_cols if c != "_outlier_flag"]

    for col_name in numeric_cols:
        series = data_frame[col_name].dropna()
        if series.nunique() <= 1:
            continue
        fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
        ax.hist(series, bins=min(30, max(5, series.nunique())), edgecolor="black", alpha=0.7)
        ax.set_title(f"{col_name} 分布")
        ax.set_xlabel(col_name)
        ax.set_ylabel("频数")
        out_path = plots_dir / f"{prefix}_hist_{col_name}.png"
        fig.tight_layout()
        fig.savefig(out_path, dpi=CHART_DPI)
        plt.close(fig)
        saved_paths.append(out_path)

    for col_name in data_frame.columns:
        if col_name == "_outlier_flag":
            continue
        if col_name in numeric_cols:
            continue
        n_unique = data_frame[col_name].nunique(dropna=False)
        if n_unique == 0 or n_unique > CATEGORICAL_MAX_CARDINALITY:
            continue
        counts = data_frame[col_name].value_counts().head(CATEGORICAL_BAR_TOP_N)
        fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
        counts.plot(kind="bar", ax=ax, color="steelblue", edgecolor="black")
        ax.set_title(f"{col_name} Top{CATEGORICAL_BAR_TOP_N}")
        ax.set_xlabel(col_name)
        ax.set_ylabel("计数")
        plt.xticks(rotation=45, ha="right")
        out_path = plots_dir / f"{prefix}_bar_{col_name}.png"
        fig.tight_layout()
        fig.savefig(out_path, dpi=CHART_DPI)
        plt.close(fig)
        saved_paths.append(out_path)

    corr_cols = numeric_cols[:CORRELATION_MAX_COLUMNS]
    if len(corr_cols) >= 2:
        corr_matrix = data_frame[corr_cols].corr()
        fig, ax = plt.subplots(figsize=(max(8, len(corr_cols)), max(6, len(corr_cols))))
        im = ax.imshow(corr_matrix, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr_cols)))
        ax.set_yticks(range(len(corr_cols)))
        ax.set_xticklabels(corr_cols, rotation=45, ha="right")
        ax.set_yticklabels(corr_cols)
        ax.set_title("数值列相关热力图")
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        out_path = plots_dir / f"{prefix}_corr_heatmap.png"
        fig.tight_layout()
        fig.savefig(out_path, dpi=CHART_DPI)
        plt.close(fig)
        saved_paths.append(out_path)

    logger.info("已生成 %d 张图表，前缀 %s", len(saved_paths), prefix)
    return saved_paths
