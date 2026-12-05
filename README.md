# THHTLab2ETL – Setup & Run Guide

Tài liệu hướng dẫn thành viên thiết lập môi trường phát triển, khởi động MySQL, nạp dữ liệu ban đầu và chạy các module của dự án THHTLab2ETL.

## 1. Yêu cầu môi trường

Cài đặt các công cụ sau trước khi bắt đầu:

| Công cụ | Mục đích |
|---|---|
| Git | Lấy mã nguồn dự án |
| Python (>= 3.14) | Chạy chương trình ETL |
| uv | Quản lý môi trường và dependencies |
| Docker Engine | Chạy MySQL |
| Docker Compose | Quản lý container MySQL |

Kiểm tra cài đặt:

```bash
git --version
python --version
uv --version
docker --version
docker compose version
```

## 2. Lấy mã nguồn dự án

Clone repository:

```bash
git clone https://github.com/AzureSenti/THHTLab2ETL.git
```

Di chuyển vào thư mục dự án:

```bash
cd THHTLab2ETL
```

Nếu đã có mã nguồn:

```bash
cd THHTLab2ETL
```

Tất cả các lệnh trong tài liệu này được thực hiện tại thư mục gốc dự án.

## 3. Thiết lập môi trường Python

### 3.1. Tạo virtual environment

```bash
uv venv
```

Kích hoạt môi trường ảo:

Linux/macOS – Bash hoặc Zsh:

```bash
source .venv/bin/activate
```

Linux – Fish:

```fish
source .venv/bin/activate.fish
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Có thể không cần kích hoạt môi trường ảo nếu sử dụng `uv run` cho các lệnh chạy chương trình.

### 3.2. Cài đặt dependencies

Sử dụng `uv sync` để cài đặt các dependencies theo cấu hình trong `pyproject.toml` và `uv.lock`:

```bash
uv sync
```

Kiểm tra các package đã cài:

```bash
uv pip list
```

## 4. Cấu hình môi trường `.env`

Tạo file `.env` tại thư mục gốc dự án.

Nếu có file mẫu:

```bash
cp .env.example .env
```

Nếu chưa có file mẫu, tạo `.env` với nội dung:

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3307
MYSQL_USER=root
MYSQL_ROOT_PASSWORD=your_password

SOURCE_DATABASE=etl_source
TARGET_DATABASE=etl_target
```

Thay `your_password` bằng mật khẩu MySQL được cấu hình trong Docker Compose.

Ý nghĩa các biến:

| Biến | Ý nghĩa |
|---|---|
| `MYSQL_HOST` | Địa chỉ MySQL |
| `MYSQL_PORT` | Cổng MySQL trên máy host |
| `MYSQL_USER` | Tài khoản kết nối |
| `MYSQL_ROOT_PASSWORD` | Mật khẩu tài khoản MySQL |
| `SOURCE_DATABASE` | Database nguồn |
| `TARGET_DATABASE` | Database đích |

**Lưu ý:**

- Không commit `.env` lên Git.
- Không ghi mật khẩu trực tiếp trong source code.
- Tên biến mật khẩu phải là `MYSQL_ROOT_PASSWORD` để tương thích với `src/utils/database.py`.

Kiểm tra biến môi trường:

```bash
uv run python -c "
import os
from dotenv import load_dotenv

load_dotenv()

print('MYSQL_HOST:', os.getenv('MYSQL_HOST'))
print('MYSQL_PORT:', os.getenv('MYSQL_PORT'))
print('MYSQL_USER:', os.getenv('MYSQL_USER'))
print('MYSQL_ROOT_PASSWORD exists:', bool(os.getenv('MYSQL_ROOT_PASSWORD')))
print('SOURCE_DATABASE:', os.getenv('SOURCE_DATABASE'))
print('TARGET_DATABASE:', os.getenv('TARGET_DATABASE'))
"
```

Không chia sẻ mật khẩu thật khi gửi output cho các thành viên khác.

## 5. Khởi động MySQL bằng Docker

### 5.1. Khởi động container

Tại thư mục gốc dự án:

```bash
docker compose up -d
```

Kiểm tra trạng thái:

```bash
docker compose ps
```

Kiểm tra container:

```bash
docker ps
```

Xem log MySQL:

```bash
docker logs etl-mysql
```

Theo dõi log liên tục:

```bash
docker logs -f etl-mysql
```

Chờ MySQL khởi động hoàn tất trước khi chạy chương trình Python.

### 5.2. Kết nối vào MySQL

```bash
docker exec -it etl-mysql mysql -uroot -p
```

Nhập mật khẩu đã cấu hình trong `.env`.

Kiểm tra database:

```sql
SHOW DATABASES;
```

Kiểm tra các bảng nguồn:

```sql
SHOW TABLES FROM etl_source;
```

Kiểm tra các bảng đích:

```sql
SHOW TABLES FROM etl_target;
```

Database cần có:

- `etl_source`
- `etl_target`

### 5.3. Khởi tạo database và schema (lần đầu)

Nếu hai database hoặc các bảng chưa tồn tại, tạo database trong MySQL:

```sql
CREATE DATABASE IF NOT EXISTS etl_source CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS etl_target CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Sau đó nạp schema từ các file SQL trong thư mục `sql/` vào container `etl-mysql` (nhập mật khẩu MySQL khi được hỏi):

```bash
docker exec -i etl-mysql mysql -uroot -p etl_source < sql/source_schema.sql
docker exec -i etl-mysql mysql -uroot -p etl_target < sql/target_schema.sql
```

Kiểm tra lại các bảng đã tạo:

```sql
SHOW TABLES FROM etl_source;
SHOW TABLES FROM etl_target;
```

### 5.4. Kiểm tra kết nối từ Python

Kiểm tra Source:

```bash
uv run python -c "
from src.utils.database import get_source_engine

engine = get_source_engine()

with engine.connect() as conn:
    print('Source connection successful!')
    print('Database:', conn.exec_driver_sql('SELECT DATABASE()').scalar())
"
```

Kiểm tra Target:

```bash
uv run python -c "
from src.utils.database import get_target_engine

engine = get_target_engine()

with engine.connect() as conn:
    print('Target connection successful!')
    print('Database:', conn.exec_driver_sql('SELECT DATABASE()').scalar())
"
```

## 6. Nạp dữ liệu ban đầu vào MySQL

Dự án sử dụng ba tập dữ liệu:

| File | Nơi nạp | Vai trò |
|---|---|---|
| `students.csv` | Đọc trực tiếp bởi ETL | Dữ liệu sinh viên |
| `majors.csv` | `etl_source.majors` | Danh mục ngành học |
| `payments.csv` | `etl_source.source_payments` | Dữ liệu thanh toán |

**Quan trọng:** `students.csv` không được nạp vào MySQL Source. Pipeline đọc trực tiếp file này.

Hai file `majors.csv` và `payments.csv` là dữ liệu seed ban đầu. Cần nạp chúng vào MySQL trước khi chạy ETL.

### 6.1. Kiểm tra các file CSV

```bash
ls -lah data/input/
```

Đảm bảo có các file:

```text
data/input/
├── students.csv
├── majors.csv
└── payments.csv
```

Kiểm tra tiêu đề và một số dòng dữ liệu:

```bash
head -n 6 data/input/majors.csv
head -n 6 data/input/payments.csv
head -n 6 data/input/students.csv
```

### 6.2. Nạp majors.csv vào MySQL

Mở MySQL:

```bash
docker exec -it etl-mysql mysql -uroot -p
```

Kiểm tra bảng:

```sql
DESCRIBE etl_source.majors;
```

Nếu bảng đã được khởi tạo đúng schema, sử dụng chức năng Import Data của MySQL Workbench hoặc công cụ quản trị MySQL tương đương:

1. Chọn database `etl_source`.
2. Chọn bảng `majors`.
3. Chọn chức năng Import Data from File.
4. Chọn file `data/input/majors.csv`.
5. Chọn định dạng CSV.
6. Bật tùy chọn bỏ qua dòng tiêu đề.
7. Kiểm tra ánh xạ cột.
8. Thực hiện import.

Sau khi nạp, kiểm tra:

```sql
SELECT COUNT(*) FROM etl_source.majors;

SELECT *
FROM etl_source.majors
ORDER BY major_code;
```

Kết quả mong đợi: 6 ngành học.

### 6.3. Nạp payments.csv vào MySQL

Tương tự, chọn bảng `etl_source.source_payments` và import file `data/input/payments.csv`.

Trước khi import:

```sql
DESCRIBE etl_source.source_payments;
```

Kiểm tra các cột CSV và ánh xạ đúng với bảng:

| Cột trong bảng | Kiểu dữ liệu |
|---|---|
| payment_id | VARCHAR(30) |
| student_code | VARCHAR(8) |
| amount | DECIMAL(12,2) |
| payment_date | DATETIME |
| payment_method | VARCHAR(30) |
| payment_status | VARCHAR(20) |
| semester | VARCHAR(10) |
| academic_year | VARCHAR(9) |
| updated_at | DATETIME |

Thực hiện import:

1. Chọn database `etl_source`.
2. Chọn bảng `source_payments`.
3. Chọn Import Data from File.
4. Chọn `data/input/payments.csv`.
5. Chọn định dạng CSV.
6. Bỏ qua dòng tiêu đề.
7. Kiểm tra ánh xạ các cột theo thứ tự tương ứng.
8. Thực hiện import.

Nếu file CSV không chứa một cột có trong bảng, cần kiểm tra schema và giá trị mặc định của cột đó trước khi import; không tự ý ánh xạ nhầm cột.

Sau khi import, kiểm tra:

```sql
SELECT COUNT(*)
FROM etl_source.source_payments;

SELECT *
FROM etl_source.source_payments
ORDER BY payment_id
LIMIT 10;
```

Kết quả mong đợi: 180 khoản thanh toán.

**Lưu ý:** Chỉ seed dữ liệu một lần trên database mới. Nếu import lại, có thể gặp lỗi trùng khóa chính `payment_id` hoặc `major_code`. Không xóa dữ liệu nguồn đang dùng chung nếu chưa thống nhất với nhóm.

### 6.4. Kiểm tra toàn bộ dữ liệu nguồn

Chạy:

```sql
SELECT
    (SELECT COUNT(*) FROM etl_source.majors) AS total_majors,
    (SELECT COUNT(*) FROM etl_source.source_payments) AS total_payments;
```

Kết quả mong đợi:

| Dataset | Số bản ghi |
|---|---:|
| Majors | 6 |
| Payments | 180 |

Đồng thời, kiểm tra file sinh viên:

```bash
wc -l data/input/students.csv
```

File có 60 bản ghi và 1 dòng tiêu đề, vì vậy kết quả mong đợi là 61 dòng.

## 7. Chạy chương trình ETL và kiểm thử

### 7.1. Chạy toàn bộ pipeline Python ETL

```bash
uv run python -m src.main
```

Lệnh này thực hiện trọn vẹn quy trình:
1. Tạo `run_id` mới trong `etl_runs` (`RUNNING`).
2. **Extract** từ `students.csv`, `etl_source.majors`, `etl_source.source_payments`.
3. **Transform** chuẩn hóa dữ liệu.
4. **Validation** phân tách dữ liệu hợp lệ và dữ liệu bị từ chối.
5. **Load** dữ liệu hợp lệ vào `etl_target` (`majors`, `students`, `payments`) bằng UPSERT và lưu bản ghi bị từ chối vào `etl_rejected_records` theo `run_id`.
6. **Quality & Logging** lưu báo cáo chất lượng vào `etl_quality_reports`, nhật ký vào `etl_logs` và cập nhật trạng thái `SUCCESS`/`FAILED` trong `etl_runs`.

### 7.2. Kiểm thử từng module

#### Kiểm thử Extract

```bash
uv run python -m tests.test_extract
```

Kết quả dự kiến:

```text
Students extracted: 60
...
Majors extracted: 6
...
Payments extracted: 180
```

#### Kiểm thử Transform

```bash
uv run python -m tests.test_transform
```

Kết quả mong đợi:

```text
ALL TRANSFORM TESTS PASSED
```

#### Kiểm thử Validation

```bash
uv run python -m tests.test_validation
```

Kết quả baseline hiện tại:

```text
[MAJORS VALIDATION]
Total records:    6
Valid records:    6
Rejected records: 0

[STUDENTS VALIDATION]
Total records:    60
Valid records:    48
Rejected records: 12

[PAYMENTS VALIDATION]
Total records:    180
Valid records:    174
Rejected records: 6
```

Các bản ghi bị từ chối là dữ liệu lỗi được cài đặt trong bộ dữ liệu kiểm thử. Không tự ý sửa CSV để làm cho tất cả bản ghi hợp lệ.

#### Kiểm thử Load

Script kiểm thử Load chạy tuần tự Extract → Transform → Validation → Load dữ liệu hợp lệ vào `etl_target` (`majors`, `students`, `payments`) và lưu các bản ghi bị từ chối vào `etl_target.etl_rejected_records`:

```bash
uv run python -m tests.test_load
```

Kết quả mong đợi ở phần tổng hợp:

```text
[TARGET DATABASE COUNTS]
Majors:   6
Students: 48
Payments: 174
Rejected records:  18
```

#### Kiểm thử Tracking & Data Quality

```bash
uv run python -m tests.test_tracking_and_quality
```

Kết quả mong đợi: `ALL TRACKING & QUALITY TESTS PASSED`.

### 7.3. Về `pytest`

Hiện tại các file trong `tests/` đang viết dưới dạng script có hàm `main()`, chưa chuyển sang test function chuẩn `pytest` (`test_*()`), đồng thời `pyproject.toml` chưa cấu hình `pythonpath = ["."]`. Vì vậy, hiện tại hãy chạy kiểm thử bằng `uv run python -m tests.test_<module>` như các mục trên. Khi đã tổ chức lại theo chuẩn `pytest`, có thể chạy:

```bash
uv run python -m pytest -v
```

## 8. Các lệnh Docker và MySQL thường dùng

Khởi động MySQL:

```bash
docker compose up -d
```

Kiểm tra container:

```bash
docker compose ps
```

Xem log:

```bash
docker logs etl-mysql
```

Dừng container:

```bash
docker compose stop
```

Khởi động lại container:

```bash
docker compose start
```

Dừng và xóa container/network:

```bash
docker compose down
```

Không dùng `docker compose down -v` nếu muốn giữ dữ liệu MySQL trong volume.

Kết nối MySQL:

```bash
docker exec -it etl-mysql mysql -uroot -p
```

Đếm dữ liệu Source:

```sql
SELECT COUNT(*) FROM etl_source.majors;

SELECT COUNT(*) FROM etl_source.source_payments;
```

Đếm dữ liệu Target:

```sql
SELECT COUNT(*) FROM etl_target.majors;

SELECT COUNT(*) FROM etl_target.students;

SELECT COUNT(*) FROM etl_target.payments;
```

## 9. Reset dữ liệu kiểm thử

Chỉ thực hiện trên môi trường development.

Sử dụng module reset database có sẵn (nhập `RESET` khi được hỏi xác nhận):

```bash
uv run python -m src.utils.reset_database
```

Hoặc reset các bảng kết quả trong Target bằng SQL:

```sql
SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE etl_target.payments;
TRUNCATE TABLE etl_target.students;
TRUNCATE TABLE etl_target.etl_logs;
TRUNCATE TABLE etl_target.etl_rejected_records;
TRUNCATE TABLE etl_target.etl_quality_reports;
TRUNCATE TABLE etl_target.etl_runs;

SET FOREIGN_KEY_CHECKS = 1;
```

Lưu ý:

- Không reset `etl_source`.
- Không xóa `etl_target.majors` trong quy trình reset thông thường.
- Kiểm tra database đang kết nối trước khi thực hiện.
- Không chạy lệnh reset trên môi trường có dữ liệu cần giữ lại.

## 10. Git workflow dành cho thành viên

Kiểm tra thay đổi:

```bash
git status
```

Cập nhật mã nguồn:

```bash
git pull
```

Tạo nhánh làm việc:

```bash
git switch -c feature/ten-chuc-nang
```

Thêm và commit:

```bash
git add .
git commit -m "feat: implement new feature"
```

Đẩy nhánh lên remote:

```bash
git push -u origin feature/ten-chuc-nang
```

Một số quy ước commit:

| Prefix | Ý nghĩa |
|---|---|
| feat | Thêm chức năng |
| fix | Sửa lỗi |
| test | Thêm hoặc sửa kiểm thử |
| docs | Cập nhật tài liệu |
| refactor | Tái cấu trúc code |
| chore | Cấu hình và bảo trì |

Không commit các file/thư mục:

```text
.env
.venv/
.idea/
__pycache__/
*.pyc
logs/
```
## 11. Tiến độ và tài liệu

Kiểm tra tiến độ hiện tại:
```text
Checklist.md
```
Tài liệu:
```text
docs/
```

---

**THHTLab2ETL – Setup & Run Guide**
