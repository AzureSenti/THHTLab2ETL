from src.extract import (
    extract_students,
    extract_majors,
    extract_payments,
)

def main():
    print("=" * 60)
    print("ETL LAB - EXTRACT MODULE")
    print("=" * 60)

    # 1. Extract students from CSV
    print("\n[1] Extracting students from CSV...")
    students = extract_students()

    print(f"Students extracted: {len(students)}")
    print(students.head(5).to_string(index=False))

    # 2. Extract majors from MySQL
    print("\n[2] Extracting majors from MySQL...")
    majors = extract_majors()

    print(f"Majors extracted: {len(majors)}")
    print(majors.to_string(index=False))

    # 3. Extract payments from MySQL
    print("\n[3] Extracting payments from MySQL...")
    payments = extract_payments()

    print(f"Payments extracted: {len(payments)}")
    print(payments.head(5).to_string(index=False))

    print("\n" + "=" * 60)
    print("EXTRACT COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
