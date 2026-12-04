import re

import pandas as pd
from email_validator import (
    validate_email,
    EmailNotValidError,
)

from src.validation.validation_result import ValidationResult


STUDENT_ID_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{3}[0-9]{3}$")

MIN_ENROLLMENT_YEAR = 2024
MAX_ENROLLMENT_YEAR = 2029


def validate_students(
    df: pd.DataFrame,
    valid_major_codes: set[str],
) -> ValidationResult:

    result = df.copy()
    errors = [[] for _ in range(len(result))]

    # Kiểm tra trường bắt buộc
    required_columns = [
        "student_id",
        "full_name",
        "date_of_birth",
        "email",
        "phone",
        "major_code",
        "enrollment_year",
        "student_status",
        "updated_at",
    ]

    for index, (_, row) in enumerate(result.iterrows()):
        for column in required_columns:
            if pd.isna(row[column]) or (
                isinstance(row[column], str) and not row[column].strip()
            ):
                errors[index].append(
                    f"{column}: Không được để trống"
                )

    # Kiểm tra định dạng student_id
    for index, (_, row) in enumerate(result.iterrows()):
        student_id = row["student_id"]

        if pd.isna(student_id):
            continue

        student_id = str(student_id)

        if not STUDENT_ID_PATTERN.fullmatch(student_id):
            errors[index].append(
                f"student_id: '{student_id}' không đúng định dạng YYMAJORNNN"
            )

    # Kiểm tra năm nhập học
    for index, (_, row) in enumerate(result.iterrows()):
        year = row["enrollment_year"]

        if pd.isna(year):
            continue

        year = int(year)

        if not MIN_ENROLLMENT_YEAR <= year <= MAX_ENROLLMENT_YEAR:
            errors[index].append(
                f"enrollment_year: Năm {year} nằm ngoài khoảng "
                f"{MIN_ENROLLMENT_YEAR}-{MAX_ENROLLMENT_YEAR}"
            )

    # Đối chiếu năm trong student_id với enrollment_year
    for index, (_, row) in enumerate(result.iterrows()):
        student_id = row["student_id"]
        enrollment_year = row["enrollment_year"]

        if pd.isna(student_id) or pd.isna(enrollment_year):
            continue

        student_id = str(student_id)

        if STUDENT_ID_PATTERN.fullmatch(student_id):
            id_year = int("20" + student_id[:2])

            if id_year != int(enrollment_year):
                errors[index].append(
                    f"student_id: Năm trong mã {id_year} "
                    f"không khớp enrollment_year {int(enrollment_year)}"
                )

    # Đối chiếu mã ngành trong student_id với major_code
    for index, (_, row) in enumerate(result.iterrows()):
        student_id = row["student_id"]
        major_code = row["major_code"]

        if pd.isna(student_id) or pd.isna(major_code):
            continue

        student_id = str(student_id)

        if STUDENT_ID_PATTERN.fullmatch(student_id):
            id_major = student_id[2:5]

            if id_major != str(major_code):
                errors[index].append(
                    f"student_id: Mã ngành trong mã {id_major} "
                    f"không khớp major_code {major_code}"
                )

    # Kiểm tra mã ngành có tồn tại trong danh mục
    for index, (_, row) in enumerate(result.iterrows()):
        major_code = row["major_code"]

        if pd.notna(major_code) and major_code not in valid_major_codes:
            errors[index].append(
                f"major_code: Ngành '{major_code}' không tồn tại "
                f"hoặc không hợp lệ trong danh mục majors"
            )

    # Kiểm tra email
    for index, (_, row) in enumerate(result.iterrows()):
        email = row["email"]

        if pd.isna(email):
            continue

        try:
            validate_email(str(email), check_deliverability=False)
        except EmailNotValidError:
            errors[index].append(
                f"email: Địa chỉ email '{email}' không hợp lệ"
            )

    # Kiểm tra số điện thoại
    for index, (_, row) in enumerate(result.iterrows()):
        phone = row["phone"]

        if pd.isna(phone):
            continue

        if not re.fullmatch(r"0[0-9]{9,10}", str(phone)):
            errors[index].append(
                f"phone: Số điện thoại '{phone}' phải gồm "
                "10-11 chữ số và bắt đầu bằng 0"
            )

    # Kiểm tra ngày sinh
    for index, (_, row) in enumerate(result.iterrows()):
        if pd.isna(row["date_of_birth"]):
            errors[index].append(
                "date_of_birth: Ngày sinh không hợp lệ"
            )

    # Kiểm tra updated_at
    for index, (_, row) in enumerate(result.iterrows()):
        if pd.isna(row["updated_at"]):
            errors[index].append(
                "updated_at: Thời gian cập nhật không hợp lệ"
            )

    # Phát hiện student_id trùng lặp
    duplicated = result["student_id"].duplicated(keep=False)

    for index, is_duplicate in enumerate(duplicated):
        if is_duplicate:
            errors[index].append(
                "student_id: Mã sinh viên bị trùng lặp"
            )

    result["validation_errors"] = errors

    valid = result[result["validation_errors"].map(len) == 0].copy()
    rejected = result[result["validation_errors"].map(len) > 0].copy()

    return ValidationResult(valid=valid, rejected=rejected)