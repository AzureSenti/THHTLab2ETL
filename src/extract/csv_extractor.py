from pathlib import Path

import pandas as pd
from pandas import DataFrame
from pandas.io.parsers import TextFileReader

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = PROJECT_ROOT / "data" / "input"


def extract_students(
    file_path: Path | None = None,
) -> DataFrame | TextFileReader:
    """
    Đọc dữ liệu sinh viên từ CSV.

    Giữ nguyên dữ liệu dạng chuỗi ở bước Extract.
    Chưa chuẩn hóa hoặc loại bỏ bản ghi lỗi.
    """

    if file_path is None:
        file_path = INPUT_DIR / "students.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file dữ liệu: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        encoding="utf-8-sig",
        dtype=str,
        keep_default_na=False,
    )

    # Lưu thông tin nguồn để truy vết khi có lỗi.
    df.insert(0, "source_row", range(2, len(df) + 2))
    df.insert(0, "source_file", file_path.name)

    return df
