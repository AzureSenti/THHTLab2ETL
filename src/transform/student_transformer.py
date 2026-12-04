import pandas as pd


def _normalize_text(
    series: pd.Series,
    uppercase: bool = False,
    lowercase: bool = False,
    collapse_spaces: bool = False,
) -> pd.Series:
    """Chuẩn hóa chuỗi nhưng không tự ý xóa bản ghi."""

    result = series.astype("string").str.strip()

    if collapse_spaces:
        result = result.str.replace(r"\s+", " ", regex=True)

    if uppercase:
        result = result.str.upper()

    if lowercase:
        result = result.str.lower()

    return result.replace("", pd.NA)


def transform_students(df: pd.DataFrame) -> pd.DataFrame:
    """
    Chuẩn hóa dữ liệu sinh viên.

    Không kiểm tra quy tắc nghiệp vụ và không loại bỏ bản ghi.
    """

    result = df.copy()

    # Chuẩn hóa các trường chuỗi
    result["student_id"] = _normalize_text(
        result["student_id"],
        uppercase=True,
    )

    result["full_name"] = _normalize_text(
        result["full_name"],
        collapse_spaces=True,
    )

    result["email"] = _normalize_text(
        result["email"],
        lowercase=True,
    )

    result["phone"] = _normalize_text(
        result["phone"],
    )

    result["major_code"] = _normalize_text(
        result["major_code"],
        uppercase=True,
    )

    result["student_status"] = _normalize_text(
        result["student_status"],
        uppercase=True,
    )

    # Lưu giá trị gốc trước khi chuyển đổi kiểu dữ liệu
    for column in ["date_of_birth", "enrollment_year", "updated_at"]:
        result[f"{column}_raw"] = result[column].copy()

    # Chuyển đổi ngày tháng
    result["date_of_birth"] = pd.to_datetime(
        result["date_of_birth"],
        errors="coerce",
    )

    result["updated_at"] = pd.to_datetime(
        result["updated_at"],
        errors="coerce",
    )

    # Chuyển năm nhập học thành số nguyên nullable
    result["enrollment_year"] = pd.to_numeric(
        result["enrollment_year"],
        errors="coerce",
    ).astype("Int64")

    return result