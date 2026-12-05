from sqlalchemy import text

from src.extract import (
    extract_majors,
    extract_payments,
    extract_students,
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
    get_target_engine,
    start_etl_run,
)
from src.validation import (
    validate_majors,
    validate_payments,
    validate_students,
)


def main():
    print("=" * 60)
    print("ETL TRACKING & DATA QUALITY TEST")
    print("=" * 60)

    run_id = start_etl_run(pipeline_name="test_tracking_and_quality")
    logger = ETLLogger(run_id=run_id)
    logger.info("PIPELINE", "Bắt đầu kiểm thử etl_runs, etl_logs, etl_quality_reports.")

    try:
        students_raw = extract_students()
        majors_raw = extract_majors()
        payments_raw = extract_payments()
        source_count = len(students_raw) + len(majors_raw) + len(payments_raw)
        logger.info("EXTRACT", f"Đã trích xuất {source_count} bản ghi từ các nguồn.")

        students_transformed = transform_students(students_raw)
        majors_transformed = transform_majors(majors_raw)
        payments_transformed = transform_payments(payments_raw)
        logger.info("TRANSFORM", "Hoàn tất chuẩn hóa dữ liệu.")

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
            f"Hợp lệ: {accepted_count}, Bị từ chối: {rejected_count}.",
        )

        report = generate_quality_report(
            majors_result=majors_result,
            students_result=students_result,
            payments_result=payments_result,
        )
        print_quality_report(report)

        saved_metrics = save_quality_report(run_id=run_id, report=report)
        logger.info("QUALITY", f"Đã lưu {saved_metrics} chỉ số vào etl_quality_reports.")

        finish_etl_run(
            run_id=run_id,
            run_status="SUCCESS",
            source_count=source_count,
            accepted_count=accepted_count,
            warning_count=0,
            rejected_count=rejected_count,
            loaded_count=0,
        )
        logger.info("PIPELINE", "Hoàn tất kiểm thử với trạng thái SUCCESS.")
    except Exception as exc:
        logger.error("PIPELINE", f"Lỗi kiểm thử: {exc}")
        finish_etl_run(run_id=run_id, run_status="FAILED")
        raise

    engine = get_target_engine()
    with engine.connect() as connection:
        run_row = connection.execute(
            text("SELECT run_id, pipeline_name, run_status, source_count, accepted_count, rejected_count FROM etl_runs WHERE run_id = :run_id"),
            {"run_id": run_id},
        ).mappings().one()

        log_count = connection.execute(
            text("SELECT COUNT(*) FROM etl_logs WHERE run_id = :run_id"),
            {"run_id": run_id},
        ).scalar_one()

        quality_count = connection.execute(
            text("SELECT COUNT(*) FROM etl_quality_reports WHERE run_id = :run_id"),
            {"run_id": run_id},
        ).scalar_one()

    assert run_row["run_status"] == "SUCCESS"
    assert run_row["source_count"] == 246
    assert run_row["accepted_count"] == 228
    assert run_row["rejected_count"] == 18
    assert log_count == 6
    assert quality_count == 9

    print("\n[DB VERIFICATION]")
    print(f"etl_runs:            {dict(run_row)}")
    print(f"etl_logs count:      {log_count}")
    print(f"etl_quality_reports: {quality_count}")
    print("\nALL TRACKING & QUALITY TESTS PASSED")


if __name__ == "__main__":
    main()
