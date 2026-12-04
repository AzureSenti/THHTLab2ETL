from decimal import Decimal, InvalidOperation

import pandas as pd


def _normalize_text(
    series: pd.Series,
    uppercase: bool = False,
) -> pd.Series:
    """Chuẩn hóa dữ liệu dạng chuỗi."""

    result = series.astype("string").str.strip()

    if uppercase:
        result = result.str.upper()

    return result.replace("", pd.NA)


def _to_decimal(value):
    """
    Chuyển giá trị thành Decimal.

    Trả về None nếu không thể chuyển đổi.
    Không sử dụng float để tránh sai lệch độ chính xác.
    """

    if value is None or pd.isna(value):
        return None

    try:
        result = Decimal(str(value).strip())

        if not result.is_finite():
            return None

        return result

    except (InvalidOperation, ValueError, TypeError):
        return None


def transform_payments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Chuẩn hóa dữ liệu thanh toán.

    Không kiểm tra trạng thái thanh toán hay tính hợp lệ
    của số tiền. Những việc đó thuộc Validation.
    """

    result = df.copy()

    # Chuẩn hóa chuỗi
    result["payment_id"] = _normalize_text(
        result["payment_id"],
        uppercase=True,
    )

    result["student_code"] = _normalize_text(
        result["student_code"],
        uppercase=True,
    )

    result["payment_method"] = _normalize_text(
        result["payment_method"],
        uppercase=True,
    )

    result["payment_status"] = _normalize_text(
        result["payment_status"],
        uppercase=True,
    )

    result["semester"] = _normalize_text(
        result["semester"],
        uppercase=True,
    )

    result["academic_year"] = _normalize_text(
        result["academic_year"],
    )

    # Lưu giá trị gốc trước khi chuyển đổi
    for column in ["amount", "payment_date", "updated_at"]:
        result[f"{column}_raw"] = result[column].copy()

    # Chuyển đổi tiền sang Decimal
    result["amount"] = result["amount"].map(_to_decimal)

    # Chuyển đổi ngày giờ
    result["payment_date"] = pd.to_datetime(
        result["payment_date"],
        errors="coerce",
    )

    result["updated_at"] = pd.to_datetime(
        result["updated_at"],
        errors="coerce",
    )

    return result