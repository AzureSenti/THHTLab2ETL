from datetime import date, datetime
from typing import Any

import pandas as pd
from sqlalchemy import MetaData, Table, func
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.engine import Engine

from src.utils.database import get_target_engine


def _clean_value(value: Any) -> Any:
    """Chuyển giá trị Pandas/Numpy về kiểu Python phù hợp với MySQL."""

    if value is None or pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def _to_date(value: Any) -> date | None:
    value = _clean_value(value)

    if value is None:
        return None

    if isinstance(value, datetime):
        return value.date()

    return value


def _to_datetime(value: Any) -> datetime | None:
    value = _clean_value(value)

    if value is None:
        return None

    return value


def _load_dataframe(
    df: pd.DataFrame,
    table_name: str,
    column_mapping: dict[str, str],
    primary_key: str,
    date_columns: tuple[str, ...] = (),
    datetime_columns: tuple[str, ...] = (),
    update_etl_timestamp: bool = False,
) -> int:
    """
    Nạp DataFrame vào MySQL bằng UPSERT.

    column_mapping:
        {tên_cột_DataFrame: tên_cột_MySQL}

    Trả về số bản ghi đã xử lý, không phải số bản ghi mới được Insert.
    """

    if df.empty:
        print(f"[LOAD] {table_name}: Không có dữ liệu.")
        return 0

    missing_columns = [
        column
        for column in column_mapping
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"DataFrame dùng cho bảng {table_name} thiếu cột: "
            f"{', '.join(missing_columns)}"
        )

    engine = get_target_engine()

    metadata = MetaData()
    table = Table(
        table_name,
        metadata,
        autoload_with=engine,
    )

    target_columns = set(table.columns.keys())

    invalid_targets = [
        column
        for column in column_mapping.values()
        if column not in target_columns
    ]

    if invalid_targets:
        raise ValueError(
            f"Bảng {table_name} không có các cột: "
            f"{', '.join(invalid_targets)}"
        )

    rows = []

    for record in df.to_dict(orient="records"):
        row = {
            target_column: _clean_value(record[source_column])
            for source_column, target_column in column_mapping.items()
        }

        for column in date_columns:
            if column in row:
                row[column] = _to_date(row[column])

        for column in datetime_columns:
            if column in row:
                row[column] = _to_datetime(row[column])

        rows.append(row)

    insert_statement = mysql_insert(table).values(rows)

    update_columns = [
        column
        for column in column_mapping.values()
        if column != primary_key
    ]

    update_values = {
        column: insert_statement.inserted[column]
        for column in update_columns
    }

    if update_etl_timestamp and "etl_updated_at" in target_columns:
        update_values["etl_updated_at"] = func.current_timestamp()

    upsert_statement = insert_statement.on_duplicate_key_update(
        **update_values
    )

    with engine.begin() as connection:
        connection.execute(upsert_statement)

    processed_count = len(rows)

    print(
        f"[LOAD] {table_name}: "
        f"{processed_count} bản ghi đã được xử lý."
    )

    return processed_count


def load_majors(df: pd.DataFrame) -> int:
    """Nạp danh mục ngành học."""

    return _load_dataframe(
        df=df,
        table_name="majors",
        primary_key="major_code",
        column_mapping={
            "major_code": "major_code",
            "major_name": "major_name",
            "faculty_code": "faculty_code",
            "faculty_name": "faculty_name",
        },
    )


def load_students(df: pd.DataFrame) -> int:
    """Nạp danh sách sinh viên hợp lệ."""

    return _load_dataframe(
        df=df,
        table_name="students",
        primary_key="student_code",
        column_mapping={
            "student_id": "student_code",
            "full_name": "full_name",
            "date_of_birth": "date_of_birth",
            "email": "email",
            "phone": "phone",
            "major_code": "major_code",
            "enrollment_year": "enrollment_year",
            "student_status": "student_status",
            "updated_at": "source_updated_at",
        },
        date_columns=("date_of_birth",),
        datetime_columns=("source_updated_at",),
        update_etl_timestamp=True,
    )


def load_payments(df: pd.DataFrame) -> int:
    """Nạp các giao dịch thanh toán hợp lệ."""

    return _load_dataframe(
        df=df,
        table_name="payments",
        primary_key="payment_id",
        column_mapping={
            "payment_id": "payment_id",
            "student_code": "student_code",
            "amount": "amount",
            "payment_date": "payment_date",
            "payment_method": "payment_method",
            "payment_status": "payment_status",
            "semester": "semester",
            "academic_year": "academic_year",
            "updated_at": "source_updated_at",
        },
        datetime_columns=(
            "payment_date",
            "source_updated_at",
        ),
        update_etl_timestamp=True,
    )
