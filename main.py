"""CSV 智能数据分析工具 CLI 入口。"""

import argparse
import sys
from pathlib import Path

from csv_analyzer.config import DEFAULT_INPUT_DIR, DEFAULT_LOG_FILE, DEFAULT_OUTPUT_DIR
from csv_analyzer.logging_setup import configure_logging
from csv_analyzer.pipeline import run_batch


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        description="批量读取本地 CSV：清洗、统计、可视化并导出 Excel。"
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=DEFAULT_INPUT_DIR,
        help=f"CSV 输入文件夹（默认：{DEFAULT_INPUT_DIR}）",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"输出根目录（默认：{DEFAULT_OUTPUT_DIR}，含 plots/ 与 reports/）",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="日志级别",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=DEFAULT_LOG_FILE,
        help=f"日志文件路径（默认：{DEFAULT_LOG_FILE}）",
    )
    return parser


def main() -> int:
    """解析参数并运行批量分析。"""
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(log_level=args.log_level, log_file=args.log_file)

    if not args.input_dir.exists():
        print(f"[错误] 输入目录不存在：{args.input_dir.resolve()}")
        return 1

    stats = run_batch(input_dir=args.input_dir, output_dir=args.output_dir)
    print(
        f"\n处理完成：共 {stats['total']} 个文件，"
        f"成功 {stats['success']}，失败 {stats['failed']}。"
    )
    print(f"图表目录：{Path(args.output_dir) / 'plots'}")
    print(f"报告目录：{Path(args.output_dir) / 'reports'}")
    return 0 if stats["failed"] == 0 or stats["success"] > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
