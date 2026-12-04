import pandas as pd

from src.validation.validation_result import ValidationResult


ALLOWED_MAJOR_CODES = {
    "ITC",
    "SWE",
    "NET",
    "BUS",
    "ACC",
    "ELE",
}


def validate_majors(df: pd.DataFrame) -> ValidationResult:
    result = df.copy()
    errors = [[] for _ in range(len(result))]

    # Kiểm tra trường bắt buộc
    required_columns = [
        "major_code",
        "major_name",
        "faculty_code",
        "faculty_name",
    ]

    for index, (_, row) in enumerate(result.iterrows()):
        for column in required_columns:
            if pd.isna(row[column]) or not str(row[column]).strip():
                errors[index].append(f"{column}: Không được để trống")

    # Kiểm tra mã ngành có hợp lệ không
    for index, (_, row) in enumerate(result.iterrows()):
        major_code = row["major_code"]

        if pd.notna(major_code) and major_code not in ALLOWED_MAJOR_CODES:
            errors[index].append(
                f"major_code: Mã ngành '{major_code}' không hợp lệ"
            )

    # Phát hiện mã ngành trùng lặp
    duplicated = result["major_code"].duplicated(keep=False)

    for index, is_duplicate in enumerate(duplicated):
        if is_duplicate:
            errors[index].append(
                "major_code: Mã ngành bị trùng lặp"
            )

    result["validation_errors"] = errors

    valid = result[result["validation_errors"].map(len) == 0].copy()
    rejected = result[result["validation_errors"].map(len) > 0].copy()

    return ValidationResult(valid=valid, rejected=rejected)