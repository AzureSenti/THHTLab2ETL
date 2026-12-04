from src.extract import (
    extract_students,
    extract_majors,
    extract_payments,
)

from src.transform import (
    transform_students,
    transform_majors,
    transform_payments,
)

from src.validation import (
    validate_majors,
    validate_students,
    validate_payments,
)


def print_result(name, result):
    print(f"\n[{name}]")
    print(f"Total records:    {result.total_records}")
    print(f"Valid records:    {result.valid_count}")
    print(f"Rejected records: {result.rejected_count}")

    if not result.rejected.empty:
        print("\nRejected records:")
        print(
            result.rejected[
                ["validation_errors"]
            ].to_string(index=False)
        )


def main():
    print("=" * 60)
    print("ETL LAB - VALIDATION MODULE TEST")
    print("=" * 60)

    # 1. Extract
    students_raw = extract_students()
    majors_raw = extract_majors()
    payments_raw = extract_payments()

    # 2. Transform
    students = transform_students(students_raw)
    majors = transform_majors(majors_raw)
    payments = transform_payments(payments_raw)

    # 3. Validate majors
    majors_result = validate_majors(majors)
    print_result("MAJORS VALIDATION", majors_result)

    valid_major_codes = set(
        majors_result.valid["major_code"].dropna().astype(str)
    )

    # 4. Validate students
    students_result = validate_students(
        students,
        valid_major_codes,
    )
    print_result("STUDENTS VALIDATION", students_result)

    valid_student_ids = set(
        students_result.valid["student_id"].dropna().astype(str)
    )

    # 5. Validate payments
    payments_result = validate_payments(
        payments,
        valid_student_ids,
    )
    print_result("PAYMENTS VALIDATION", payments_result)

    # 6. Kiểm tra tổng số bản ghi
    assert majors_result.total_records == len(majors)
    assert students_result.total_records == len(students)
    assert payments_result.total_records == len(payments)

    # 7. Kiểm tra không có bản ghi bị phân loại đồng thời
    assert (
        majors_result.valid_count + majors_result.rejected_count
        == len(majors)
    )

    assert (
        students_result.valid_count + students_result.rejected_count
        == len(students)
    )

    assert (
        payments_result.valid_count + payments_result.rejected_count
        == len(payments)
    )

    print("\n" + "=" * 60)
    print("ALL VALIDATION TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()