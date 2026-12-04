import pandas as pd

from src.validation.validation_result import ValidationResult


def validate_payments(
    df: pd.DataFrame,
    valid_student_ids: set[str],
) -> ValidationResult:

    result = df.copy()
    errors = [[] for _ in range(len(result))]

    required_columns = [
        "payment_id",
        "student_code",
        "amount",
        "payment_date",
        "payment_method",
        "payment_status",
        "semester",
        "academic_year",
        "updated_at",
    ]

    # Kiểm tra trường bắt buộc
    for index, (_, row) in enumerate(result.iterrows()):
        for column in required_columns:
            if pd.isna(row[column]) or (
                isinstance(row[column], str) and not row[column].strip()
            ):
                errors[index].append(
                    f"{column}: Không được để trống"
                )

    # Kiểm tra payment_id trùng lặp
    duplicated = result["payment_id"].duplicated(keep=False)

    for index, is_duplicate in enumerate(duplicated):
        if is_duplicate:
            errors[index].append(
                "payment_id: Mã thanh toán bị trùng lặp"
            )

    # Kiểm tra student_code có tồn tại trong danh sách sinh viên hợp lệ
    for index, (_, row) in enumerate(result.iterrows()):
        student_code = row["student_code"]

        if pd.isna(student_code):
            continue

        if student_code not in valid_student_ids:
            errors[index].append(
                f"student_code: Không tìm thấy sinh viên hợp lệ "
                f"có mã '{student_code}'"
            )

    # Kiểm tra số tiền
    for index, (_, row) in enumerate(result.iterrows()):
        amount = row["amount"]

        if pd.isna(amount):
            continue

        if amount <= 0:
            errors[index].append(
                f"amount: Số tiền {amount} phải lớn hơn 0"
            )

    # Kiểm tra ngày thanh toán
    for index, (_, row) in enumerate(result.iterrows()):
        if pd.isna(row["payment_date"]):
            errors[index].append(
                "payment_date: Ngày thanh toán không hợp lệ"
            )

    # Kiểm tra thời gian cập nhật
    for index, (_, row) in enumerate(result.iterrows()):
        if pd.isna(row["updated_at"]):
            errors[index].append(
                "updated_at: Thời gian cập nhật không hợp lệ"
            )

    result["validation_errors"] = errors

    valid = result[result["validation_errors"].map(len) == 0].copy()
    rejected = result[result["validation_errors"].map(len) > 0].copy()

    return ValidationResult(valid=valid, rejected=rejected)