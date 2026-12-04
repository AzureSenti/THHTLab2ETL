
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3307")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = quote_plus(os.getenv("MYSQL_ROOT_PASSWORD", ""))
TARGET_DATABASE = os.getenv("TARGET_DATABASE", "etl_target")

DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}:{MYSQL_PORT}/{TARGET_DATABASE}"
)

engine = create_engine(DATABASE_URL)

TABLES = [
    "payments",
    "students",
    "etl_logs",
    "etl_rejected_records",
    "etl_quality_reports",
    "etl_runs",
]


def reset_database():
    print(f"Database sẽ được reset: {TARGET_DATABASE}")
    confirmation = input("Nhập RESET để xác nhận: ")

    if confirmation != "RESET":
        print("Đã hủy reset.")
        return

    with engine.connect() as connection:
        connection.execute(
            text("SET FOREIGN_KEY_CHECKS = 0")
        )

        try:
            for table in TABLES:
                connection.execute(
                    text(f"TRUNCATE TABLE `{table}`")
                )
                print(f"Đã xóa dữ liệu: {table}")

        finally:
            connection.execute(
                text("SET FOREIGN_KEY_CHECKS = 1")
            )

    print("Reset ETL target hoàn tất.")


if __name__ == "__main__":
    reset_database()
