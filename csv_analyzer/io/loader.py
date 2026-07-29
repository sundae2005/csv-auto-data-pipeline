"""CSV 文件加载与批量扫描。"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def list_csv_files(input_dir: Path | str) -> list[Path]:
    """扫描文件夹内所有 .csv 文件（排序后返回）。

    Args:
        input_dir: 待扫描的目录路径。

    Returns:
        排序后的 CSV 文件 Path 列表；目录不存在或非目录时返回空列表。
    """
    dir_path = Path(input_dir)
    if not dir_path.exists():
        logger.error("输入目录不存在：%s", dir_path.resolve())
        return []
    if not dir_path.is_dir():
        logger.error("输入路径不是文件夹：%s", dir_path.resolve())
        return []

    csv_files = sorted(
        p for p in dir_path.iterdir() if p.is_file() and p.suffix.lower() == ".csv"
    )
    logger.info("在 %s 中发现 %d 个 CSV 文件", dir_path.resolve(), len(csv_files))
    return csv_files


def load_csv(file_path: Path | str) -> pd.DataFrame | None:
    """从指定路径加载 CSV 并返回 DataFrame。

    读取前检查路径是否存在且为文件；失败时记录中文友好日志并返回 None。

    Args:
        file_path: CSV 相对或绝对路径。

    Returns:
        成功时返回 DataFrame；失败返回 None。
    """
    path_obj = Path(file_path)

    if not path_obj.exists():
        logger.error("找不到文件：%s — 请检查路径是否正确。", path_obj.resolve())
        return None
    if not path_obj.is_file():
        logger.error("路径不是文件：%s — 请传入 CSV 文件路径。", path_obj.resolve())
        return None

    try:
        data_frame = pd.read_csv(path_obj)
    except PermissionError:
        logger.error("无权限读取文件：%s — 请关闭占用该文件的程序。", path_obj.resolve())
        return None
    except pd.errors.EmptyDataError:
        logger.error("文件为空或无可解析内容：%s", path_obj.name)
        return None
    except pd.errors.ParserError as parser_error:
        logger.error("CSV 解析失败：%s — 详情：%s", path_obj.name, parser_error)
        return None
    except UnicodeDecodeError as decode_error:
        logger.error(
            "默认编码无法解码文件：%s — 详情：%s — 建议保存为 UTF-8。",
            path_obj.name,
            decode_error,
        )
        return None
    except OSError as io_error:
        logger.error("读取文件 I/O 错误：%s — 详情：%s", path_obj.resolve(), io_error)
        return None
    except Exception as unknown_error:
        logger.error("读取 CSV 时发生未预期错误：%s — 详情：%s", path_obj.name, unknown_error)
        return None

    logger.info(
        "成功加载 %s：%d 行 × %d 列",
        path_obj.name,
        len(data_frame),
        len(data_frame.columns),
    )
    return data_frame
