from pandas.api.types import is_datetime64_any_dtype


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


def main():
    print("=" * 60)
    print("ETL LAB - TRANSFORM MODULE TEST")
    print("=" * 60)

    # 1. Students
    print("\n[1] Transforming students...")

    students_raw = extract_students()
    students = transform_students(students_raw)

    print(f"Input records: {len(students_raw)}")
    print(f"Output records: {len(students)}")
    print("\nTransformed students:")
    print(
        students[
            [
                "student_id",
                "full_name",
                "email",
                "major_code",
                "enrollment_year",
                "student_status",
            ]
        ].head(5).to_string(index=False)
    )

    # 2. Majors
    print("\n[2] Transforming majors...")

    majors_raw = extract_majors()
    majors = transform_majors(majors_raw)

    print(f"Input records: {len(majors_raw)}")
    print(f"Output records: {len(majors)}")
    print("\nTransformed majors:")
    print(majors.to_string(index=False))

    # 3. Payments
    print("\n[3] Transforming payments...")

    payments_raw = extract_payments()
    payments = transform_payments(payments_raw)

    print(f"Input records: {len(payments_raw)}")
    print(f"Output records: {len(payments)}")
    print("\nTransformed payments:")
    print(
        payments[
            [
                "payment_id",
                "student_code",
                "amount",
                "payment_date",
                "payment_method",
                "payment_status",
            ]
        ].head(5).to_string(index=False)
    )

    # 4. Kiểm tra số lượng
    assert len(students) == len(students_raw)
    assert len(majors) == len(majors_raw)
    assert len(payments) == len(payments_raw)

    # 5. Kiểm tra kiểu dữ liệu
    assert str(students["enrollment_year"].dtype) == "Int64"
    assert is_datetime64_any_dtype(students["date_of_birth"])
    assert is_datetime64_any_dtype(students["updated_at"])
    assert is_datetime64_any_dtype(payments["payment_date"])
    assert is_datetime64_any_dtype(payments["updated_at"])

    print("\n" + "=" * 60)
    print("ALL TRANSFORM TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()