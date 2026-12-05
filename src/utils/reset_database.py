import argparse

from sqlalchemy import text

from src.utils.database import get_target_engine

RESULT_TABLES = [
    "payments",
    "students",
    "etl_logs",
    "etl_rejected_records",
    "etl_quality_reports",
    "etl_runs",
]


def _get_table_counts(connection, tables: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table in tables:
        counts[table] = int(
            connection.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar_one()
        )
    return counts


def reset_database(auto_confirm: bool = False, include_majors: bool = False) -> dict[str, int]:
    """Xóa toàn bộ dữ liệu kết quả các lần chạy trước trong `etl_target`."""

    tables_to_truncate = list(RESULT_TABLES)
    if include_majors:
        tables_to_truncate.append("majors")

    engine = get_target_engine()

    with engine.connect() as connection:
        before_counts = _get_table_counts(connection, tables_to_truncate)

    print("Số bản ghi hiện tại trong etl_target:")
    for table, count in before_counts.items():
        print(f"  - {table}: {count}")

    if not auto_confirm:
        confirmation = input("\nNhập RESET để xác nhận xóa dữ liệu kết quả: ")
        if confirmation.strip() != "RESET":
            print("Đã hủy reset.")
            return before_counts

    with engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        try:
            for table in tables_to_truncate:
                connection.execute(text(f"TRUNCATE TABLE `{table}`"))
                print(f"Đã xóa dữ liệu (TRUNCATE): {table}")
        finally:
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    with engine.connect() as connection:
        after_counts = _get_table_counts(connection, tables_to_truncate)

    print("\nReset etl_target hoàn tất (etl_source được giữ nguyên).")
    return after_counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Xóa toàn bộ kết quả các lần chạy ETL trước trong etl_target."
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Bỏ qua bước nhập xác nhận RESET.",
    )
    parser.add_argument(
        "--include-majors",
        action="store_true",
        help="Xóa thêm bảng etl_target.majors (mặc định giữ lại).",
    )
    args = parser.parse_args()

    reset_database(
        auto_confirm=args.yes,
        include_majors=args.include_majors,
    )


if __name__ == "__main__":
    main()
