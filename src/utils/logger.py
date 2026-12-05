from datetime import datetime
from typing import Literal

from sqlalchemy import MetaData, Table

from src.utils.database import get_target_engine

RunStatus = Literal["RUNNING", "SUCCESS", "FAILED"]
LogLevel = Literal["INFO", "WARNING", "ERROR"]

VALID_RUN_STATUSES = {"RUNNING", "SUCCESS", "FAILED"}
VALID_LOG_LEVELS = {"INFO", "WARNING", "ERROR"}


def _get_table(table_name: str):
    engine = get_target_engine()
    metadata = MetaData()
    table = Table(table_name, metadata, autoload_with=engine)
    return engine, table


def start_etl_run(pipeline_name: str = "python_etl") -> int:
    """Khởi tạo một bản ghi mới trong bảng `etl_runs` với trạng thái RUNNING."""

    engine, table = _get_table("etl_runs")

    with engine.begin() as connection:
        result = connection.execute(
            table.insert().values(
                pipeline_name=pipeline_name,
                started_at=datetime.now(),
                run_status="RUNNING",
                source_count=0,
                accepted_count=0,
                warning_count=0,
                rejected_count=0,
                loaded_count=0,
            )
        )
        run_id = int(result.inserted_primary_key[0])

    return run_id


def finish_etl_run(
    run_id: int,
    run_status: RunStatus,
    source_count: int = 0,
    accepted_count: int = 0,
    warning_count: int = 0,
    rejected_count: int = 0,
    loaded_count: int = 0,
) -> None:
    """Cập nhật trạng thái kết thúc và số liệu thống kê cho một lần chạy ETL."""

    if run_status not in VALID_RUN_STATUSES:
        raise ValueError(
            f"Trạng thái run_status không hợp lệ: {run_status}"
        )

    engine, table = _get_table("etl_runs")

    with engine.begin() as connection:
        connection.execute(
            table.update()
            .where(table.c.run_id == run_id)
            .values(
                finished_at=datetime.now(),
                run_status=run_status,
                source_count=source_count,
                accepted_count=accepted_count,
                warning_count=warning_count,
                rejected_count=rejected_count,
                loaded_count=loaded_count,
            )
        )


def log_etl_event(
    run_id: int | None,
    step_name: str,
    message: str,
    log_level: LogLevel = "INFO",
    print_console: bool = True,
) -> None:
    """Ghi một sự kiện xử lý vào bảng `etl_logs` (và in ra console nếu bật)."""

    if log_level not in VALID_LOG_LEVELS:
        raise ValueError(f"Mức độ log không hợp lệ: {log_level}")

    if print_console:
        run_prefix = f"[run_id={run_id}] " if run_id is not None else ""
        print(f"[{log_level}] {run_prefix}[{step_name}] {message}")

    engine, table = _get_table("etl_logs")

    with engine.begin() as connection:
        connection.execute(
            table.insert().values(
                run_id=run_id,
                step_name=step_name,
                log_level=log_level,
                message=message,
            )
        )


class ETLLogger:
    """Wrapper gắn sẵn `run_id` để ghi log thuận tiện trong suốt pipeline."""

    def __init__(self, run_id: int | None = None, print_console: bool = True):
        self.run_id = run_id
        self.print_console = print_console

    def log(
        self,
        step_name: str,
        message: str,
        log_level: LogLevel = "INFO",
    ) -> None:
        log_etl_event(
            run_id=self.run_id,
            step_name=step_name,
            message=message,
            log_level=log_level,
            print_console=self.print_console,
        )

    def info(self, step_name: str, message: str) -> None:
        self.log(step_name=step_name, message=message, log_level="INFO")

    def warning(self, step_name: str, message: str) -> None:
        self.log(step_name=step_name, message=message, log_level="WARNING")

    def error(self, step_name: str, message: str) -> None:
        self.log(step_name=step_name, message=message, log_level="ERROR")
