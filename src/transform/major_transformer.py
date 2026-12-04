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


def transform_majors(df: pd.DataFrame) -> pd.DataFrame:
    """
    Chuẩn hóa danh mục ngành học.

    Không kiểm tra mã ngành có tồn tại hay bị trùng.
    Các kiểm tra này thuộc Validation.
    """

    result = df.copy()

    result["major_code"] = _normalize_text(
        result["major_code"],
        uppercase=True,
    )

    result["major_name"] = _normalize_text(
        result["major_name"],
    )

    result["faculty_code"] = _normalize_text(
        result["faculty_code"],
        uppercase=True,
    )

    result["faculty_name"] = _normalize_text(
        result["faculty_name"],
    )

    return result