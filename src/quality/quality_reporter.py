import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from sqlalchemy import MetaData, Table

from src.utils.database import get_target_engine
from src.validation.validation_result import ValidationResult


def _calculate_rate(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    rate = (Decimal(numerator) / Decimal(denominator)) * Decimal(100)
    return float(rate.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _summarize_dataset(name: str, result: ValidationResult) -> dict[str, Any]:
    total = result.total_records
    valid = result.valid_count
    rejected = result.rejected_count

    error_counter: Counter[str] = Counter()
    duplicate_records = 0

    if not result.rejected.empty and "validation_errors" in result.rejected.columns:
        for errors in result.rejected["validation_errors"]:
            error_list = (
                list(errors)
                if isinstance(errors, (list, tuple))
                else [str(errors)]
            )
            has_duplicate = False
            for err in error_list:
                err_text = str(err)
                error_counter[err_text] += 1
                if "trùng" in err_text.lower() or "duplicate" in err_text.lower():
                    has_duplicate = True
            if has_duplicate:
                duplicate_records += 1

    return {
        "dataset": name,
        "total_records": total,
        "valid_records": valid,
        "rejected_records": rejected,
        "duplicate_records": duplicate_records,
        "validity_rate": _calculate_rate(valid, total),
        "error_counts": dict(error_counter),
    }


def generate_quality_report(
    majors_result: ValidationResult,
    students_result: ValidationResult,
    payments_result: ValidationResult,
    loaded_counts: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Tổng hợp các chỉ số chất lượng dữ liệu từ kết quả Validation."""

    datasets = {
        "majors": _summarize_dataset("majors", majors_result),
        "students": _summarize_dataset("students", students_result),
        "payments": _summarize_dataset("payments", payments_result),
    }

    total_records = sum(item["total_records"] for item in datasets.values())
    valid_records = sum(item["valid_records"] for item in datasets.values())
    rejected_records = sum(item["rejected_records"] for item in datasets.values())
    duplicate_records = sum(item["duplicate_records"] for item in datasets.values())

    error_by_type: Counter[str] = Counter()
    for item in datasets.values():
        error_by_type.update(item["error_counts"])

    return {
        "overall": {
            "total_records": total_records,
            "valid_records": valid_records,
            "rejected_records": rejected_records,
            "duplicate_records": duplicate_records,
            "validity_rate": _calculate_rate(valid_records, total_records),
            "loaded_counts": loaded_counts or {},
        },
        "datasets": datasets,
        "error_by_type": dict(error_by_type),
    }


def save_quality_report(run_id: int, report: dict[str, Any]) -> int:
    """Lưu báo cáo chất lượng dữ liệu vào bảng `etl_quality_reports`."""

    overall = report["overall"]
    datasets = report["datasets"]
    error_by_type = report["error_by_type"]

    rows = [
        {
            "run_id": run_id,
            "metric_name": "overall_total_records",
            "metric_value": Decimal(overall["total_records"]),
            "details": json.dumps(
                {k: v["total_records"] for k, v in datasets.items()},
                ensure_ascii=False,
            ),
        },
        {
            "run_id": run_id,
            "metric_name": "overall_valid_records",
            "metric_value": Decimal(overall["valid_records"]),
            "details": json.dumps(
                {k: v["valid_records"] for k, v in datasets.items()},
                ensure_ascii=False,
            ),
        },
        {
            "run_id": run_id,
            "metric_name": "overall_rejected_records",
            "metric_value": Decimal(overall["rejected_records"]),
            "details": json.dumps(
                {k: v["rejected_records"] for k, v in datasets.items()},
                ensure_ascii=False,
            ),
        },
        {
            "run_id": run_id,
            "metric_name": "overall_validity_rate",
            "metric_value": Decimal(str(overall["validity_rate"])),
            "details": json.dumps(
                {k: v["validity_rate"] for k, v in datasets.items()},
                ensure_ascii=False,
            ),
        },
        {
            "run_id": run_id,
            "metric_name": "duplicate_records",
            "metric_value": Decimal(overall["duplicate_records"]),
            "details": json.dumps(
                {k: v["duplicate_records"] for k, v in datasets.items()},
                ensure_ascii=False,
            ),
        },
        {
            "run_id": run_id,
            "metric_name": "validation_error_summary",
            "metric_value": Decimal(sum(error_by_type.values())),
            "details": json.dumps(
                {
                    "by_type": error_by_type,
                    "by_dataset": {
                        k: v["error_counts"] for k, v in datasets.items()
                    },
                },
                ensure_ascii=False,
            ),
        },
    ]

    for dataset_name, summary in datasets.items():
        rows.append(
            {
                "run_id": run_id,
                "metric_name": f"{dataset_name}_validity_rate",
                "metric_value": Decimal(str(summary["validity_rate"])),
                "details": json.dumps(summary, ensure_ascii=False),
            }
        )

    engine = get_target_engine()
    metadata = MetaData()
    table = Table("etl_quality_reports", metadata, autoload_with=engine)

    with engine.begin() as connection:
        connection.execute(table.insert(), rows)

    return len(rows)


def print_quality_report(report: dict[str, Any]) -> None:
    """In báo cáo chất lượng dữ liệu ra console."""

    overall = report["overall"]
    datasets = report["datasets"]

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    for name, item in datasets.items():
        print(
            f"- {name:<10} | Total: {item['total_records']:>3} "
            f"| Valid: {item['valid_records']:>3} "
            f"| Rejected: {item['rejected_records']:>2} "
            f"| Duplicates: {item['duplicate_records']:>2} "
            f"| Validity: {item['validity_rate']:>6.2f}%"
        )

    print("-" * 60)
    print(
        f"OVERALL      | Total: {overall['total_records']:>3} "
        f"| Valid: {overall['valid_records']:>3} "
        f"| Rejected: {overall['rejected_records']:>2} "
        f"| Duplicates: {overall['duplicate_records']:>2} "
        f"| Validity: {overall['validity_rate']:>6.2f}%"
    )
    print("=" * 60)
