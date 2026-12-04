import pandas as pd
from sqlalchemy import text

from src.utils.database import get_source_engine


def extract_majors() -> pd.DataFrame:
    """Đọc danh mục ngành học từ MySQL source."""

    query = text("""
        SELECT
            major_code,
            major_name,
            faculty_code,
            faculty_name
        FROM majors
        ORDER BY major_code
    """)

    engine = get_source_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def extract_payments() -> pd.DataFrame:
    """Đọc dữ liệu thanh toán từ MySQL source."""

    query = text("""
        SELECT
            payment_id,
            student_code,
            amount,
            payment_date,
            payment_method,
            payment_status,
            semester,
            academic_year,
            updated_at
        FROM source_payments
        ORDER BY payment_id
    """)

    engine = get_source_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)
