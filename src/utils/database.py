import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine

load_dotenv()


def get_database_engine(database_name: str) -> Engine:
    """Tạo SQLAlchemy Engine cho database được chỉ định."""

    required_variables = [
        "MYSQL_HOST",
        "MYSQL_PORT",
        "MYSQL_USER",
        "MYSQL_ROOT_PASSWORD",
    ]

    missing = [
        variable
        for variable in required_variables
        if os.getenv(variable) is None
    ]

    if missing:
        raise RuntimeError(
            f"Thiếu biến môi trường trong .env: {', '.join(missing)}"
        )

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_ROOT_PASSWORD"),
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3307")),
        database=database_name,
        query={"charset": "utf8mb4"},
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=3600,
    )


def get_source_engine() -> Engine:
    return get_database_engine(
        os.getenv("SOURCE_DATABASE", "etl_source")
    )


def get_target_engine() -> Engine:
    return get_database_engine(
        os.getenv("TARGET_DATABASE", "etl_target")
    )
