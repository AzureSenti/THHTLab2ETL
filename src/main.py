from typing import Any

from src.extract import (
    extract_majors,
    extract_payments,
    extract_students,
)
from src.load import (
    load_majors,
    load_payments,
    load_rejected_records,
    load_students,
)
from src.quality import (
    generate_quality_report,
    print_quality_report,
    save_quality_report,
)
from src.transform import (
    transform_majors,
    transform_payments,
    transform_students,
)
from src.utils import (
    ETLLogger,
    finish_etl_run,
    start_etl_run,
)
from src.validation import (
    validate_majors,
    validate_payments,
    validate_students,
)


def run_pipeline(pipeline_name: str = "python_etl") -> dict[str, Any]:
    """Điều phối toàn bộ quy trình ETL: Extract -> Transform -> Validation -> Load."""

    run_id = start_etl_run(pipeline_name=pipeline_name)
    logger = ETLLogger(run_id=run_id)

    source_count = 0
    accepted_count = 0
    rejected_count = 0
    loaded_count = 0

    logger.info("PIPELINE", f"Bắt đầu chạy pipeline '{pipeline_name}'.")

    try:
        # 1. EXTRACT
        students_raw = extract_students()
        majors_raw = extract_majors()
        payments_raw = extract_payments()

        source_count = len(students_raw) + len(majors_raw) + len(payments_raw)
        logger.info(
            "EXTRACT",
            (
                f"Trích xuất hoàn tất: students={len(students_raw)}, "
                f"majors={len(majors_raw)}, payments={len(payments_raw)} "
                f"(tổng={source_count})."
            ),
        )

        # 2. TRANSFORM
        students_transformed = transform_students(students_raw)
        majors_transformed = transform_majors(majors_raw)
        payments_transformed = transform_payments(payments_raw)
        logger.info("TRANSFORM", "Chuẩn hóa dữ liệu hoàn tất.")

        # 3. VALIDATION
        majors_result = validate_majors(majors_transformed)
        valid_major_codes = set(majors_result.valid["major_code"])

        students_result = validate_students(students_transformed, valid_major_codes)
        valid_student_ids = set(students_result.valid["student_id"])

        payments_result = validate_payments(payments_transformed, valid_student_ids)

        accepted_count = (
            majors_result.valid_count
            + students_result.valid_count
            + payments_result.valid_count
        )
        rejected_count = (
            majors_result.rejected_count
            + students_result.rejected_count
            + payments_result.rejected_count
        )
        logger.info(
            "VALIDATION",
            f"Xác thực hoàn tất: hợp lệ={accepted_count}, bị từ chối={rejected_count}.",
        )

        # 4. LOAD
        loaded_majors = load_majors(majors_result.valid)
        loaded_students = load_students(students_result.valid)
        loaded_payments = load_payments(payments_result.valid)
        loaded_count = loaded_majors + loaded_students + loaded_payments

        rejected_students = load_rejected_records(
            df=students_result.rejected,
            source_name="students",
            source_key_column="student_id",
            run_id=run_id,
        )
        rejected_payments = load_rejected_records(
            df=payments_result.rejected,
            source_name="payments",
            source_key_column="payment_id",
            run_id=run_id,
        )
        rejected_majors = load_rejected_records(
            df=majors_result.rejected,
            source_name="majors",
            source_key_column="major_code",
            run_id=run_id,
        )
        saved_rejected = rejected_students + rejected_payments + rejected_majors

        logger.info(
            "LOAD",
            f"Nạp dữ liệu hoàn tất: đã nạp={loaded_count}, bản ghi từ chối đã lưu={saved_rejected}.",
        )

        # 5. DATA QUALITY REPORT
        loaded_counts = {
            "majors": loaded_majors,
            "students": loaded_students,
            "payments": loaded_payments,
        }
        report = generate_quality_report(
            majors_result=majors_result,
            students_result=students_result,
            payments_result=payments_result,
            loaded_counts=loaded_counts,
        )
        saved_metrics = save_quality_report(run_id=run_id, report=report)
        print_quality_report(report)
        logger.info("QUALITY", f"Đã lưu {saved_metrics} chỉ số chất lượng dữ liệu.")

        # 6. FINISH RUN
        finish_etl_run(
            run_id=run_id,
            run_status="SUCCESS",
            source_count=source_count,
            accepted_count=accepted_count,
            warning_count=0,
            rejected_count=rejected_count,
            loaded_count=loaded_count,
        )
        logger.info("PIPELINE", f"Pipeline '{pipeline_name}' hoàn tất (SUCCESS).")

        return {
            "run_id": run_id,
            "run_status": "SUCCESS",
            "source_count": source_count,
            "accepted_count": accepted_count,
            "rejected_count": rejected_count,
            "loaded_count": loaded_count,
            "loaded_counts": loaded_counts,
            "saved_rejected": saved_rejected,
        }

    except Exception as exc:
        try:
            logger.error("PIPELINE", f"Pipeline thất bại: {exc}")
        except Exception as log_exc:
            print(f"[ERROR] Không thể ghi log lỗi vào DB: {log_exc}")

        try:
            finish_etl_run(
                run_id=run_id,
                run_status="FAILED",
                source_count=source_count,
                accepted_count=accepted_count,
                warning_count=0,
                rejected_count=rejected_count,
                loaded_count=loaded_count,
            )
        except Exception as finish_exc:
            print(f"[ERROR] Không thể cập nhật trạng thái FAILED vào DB: {finish_exc}")

        raise


def main() -> None:
    print("=" * 60)
    print("THHTLab2ETL - PYTHON ETL PIPELINE")
    print("=" * 60)
    summary = run_pipeline()
    print("\n" + "=" * 60)
    print("PIPELINE SUMMARY")
    print("=" * 60)
    print(f"Run ID:         {summary['run_id']}")
    print(f"Status:         {summary['run_status']}")
    print(f"Source count:   {summary['source_count']}")
    print(f"Accepted count: {summary['accepted_count']}")
    print(f"Rejected count: {summary['rejected_count']}")
    print(f"Loaded count:   {summary['loaded_count']}")


if __name__ == "__main__":
    main()
