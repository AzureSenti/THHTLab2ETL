from sqlalchemy import text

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

from src.load import (
    load_majors,
    load_students,
    load_payments,
    load_rejected_records,
)

from src.utils.database import get_target_engine


def main():
    print("=" * 60)
    print("ETL LOAD MODULE TEST")
    print("=" * 60)

    # --------------------------------------------------
    # 1. EXTRACT
    # --------------------------------------------------

    students_raw = extract_students()
    majors_raw = extract_majors()
    payments_raw = extract_payments()

    # --------------------------------------------------
    # 2. TRANSFORM
    # --------------------------------------------------

    students_transformed = transform_students(students_raw)
    majors_transformed = transform_majors(majors_raw)
    payments_transformed = transform_payments(payments_raw)

    # --------------------------------------------------
    # 3. VALIDATION
    # --------------------------------------------------

    majors_result = validate_majors(majors_transformed)

    valid_major_codes = set(
        majors_result.valid["major_code"]
    )

    students_result = validate_students(
        students_transformed,
        valid_major_codes,
    )

    valid_student_ids = set(
        students_result.valid["student_id"]
    )

    payments_result = validate_payments(
        payments_transformed,
        valid_student_ids,
    )

    # --------------------------------------------------
    # 4. LOAD
    # --------------------------------------------------

    print("\n[LOAD MAJORS]")

    loaded_majors = load_majors(
        majors_result.valid
    )

    print("\n[LOAD STUDENTS]")

    loaded_students = load_students(
        students_result.valid
    )

    print("\n[LOAD PAYMENTS]")

    loaded_payments = load_payments(
        payments_result.valid
    )

    print("\n[LOAD REJECTED RECORDS]")

    rejected_students = load_rejected_records(
        df=students_result.rejected,
        source_name="students",
        source_key_column="student_id",
    )

    rejected_payments = load_rejected_records(
        df=payments_result.rejected,
        source_name="payments",
        source_key_column="payment_id",
    )

    rejected_majors = load_rejected_records(
        df=majors_result.rejected,
        source_name="majors",
        source_key_column="major_code",
    )

    total_rejected = (
        rejected_students
        + rejected_payments
        + rejected_majors
    )

    # --------------------------------------------------
    # 5. VERIFY TARGET DATABASE
    # --------------------------------------------------

    engine = get_target_engine()

    with engine.connect() as connection:
        majors_count = connection.execute(
            text("SELECT COUNT(*) FROM majors")
        ).scalar_one()

        students_count = connection.execute(
            text("SELECT COUNT(*) FROM students")
        ).scalar_one()

        payments_count = connection.execute(
            text("SELECT COUNT(*) FROM payments")
        ).scalar_one()

        rejected_count = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM etl_rejected_records
            """)
        ).scalar_one()

    print("\n" + "=" * 60)
    print("LOAD SUMMARY")
    print("=" * 60)

    print(f"Majors processed:   {loaded_majors}")
    print(f"Students processed: {loaded_students}")
    print(f"Payments processed: {loaded_payments}")

    print("\n[TARGET DATABASE COUNTS]")

    print(f"Majors:   {majors_count}")
    print(f"Students: {students_count}")
    print(f"Payments: {payments_count}")
    print(f"Rejected records:  {total_rejected}")
    print(f"Rejected in DB:    {rejected_count}")

    print("\nALL LOAD TESTS COMPLETED")


if __name__ == "__main__":
    main()
