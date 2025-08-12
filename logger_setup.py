import logging
import logging.handlers
from pathlib import Path


def setup_logger(name):
    logger = logging.getLogger(name)

    # 关键检查：避免重复配置handler
    if logger.handlers:
        return logger  # Logger已经配置过，直接返回

    logger.setLevel(logging.DEBUG)

    # 创建日志目录
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # 控制台Handler（仅INFO级别）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # 主文件Handler（按天轮转）
    file_handler = logging.handlers.TimedRotatingFileHandler(
        filename=log_dir / "app.log",
        when='midnight',
        backupCount=7,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)

    # 错误日志Handler（单独文件）
    error_handler = logging.FileHandler(
        filename=log_dir / "error.log",
        mode='a',
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)

    # 统一格式化
    formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)-8s | %(filename)s:%(lineno)d - %(message)s'
    )

    # 应用格式化和添加handler
    for handler in [console_handler, file_handler, error_handler]:
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    # 禁止日志传递给父logger（防止重复）
    logger.propagate = False

    return logger
