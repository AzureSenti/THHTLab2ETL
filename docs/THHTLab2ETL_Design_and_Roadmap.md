# Lab 02 -- ETL: Tổng hợp thiết kế và lộ trình triển khai

## 1. Tổng quan dự án

### 1.1. Mục tiêu

Lab nghiên cứu, triển khai và so sánh ba phương pháp xây dựng hệ thống
ETL:

1.  **Python ETL:** xây dựng pipeline ETL bằng Python.
2.  **Apache Hop:** xây dựng pipeline bằng Apache Hop theo hướng
    on-premises.
3.  **AWS Glue:** triển khai ETL trên nền tảng cloud.

Dữ liệu sử dụng là dữ liệu giả lập về sinh viên và thanh toán học phí.
Phiên bản Python được triển khai trước; sau đó cùng dữ liệu đầu vào và
quy tắc nghiệp vụ sẽ được tái sử dụng cho Apache Hop và AWS Glue để so
sánh công bằng.

### 1.2. Mục tiêu kỹ thuật

  Nhóm chức năng        Yêu cầu
  --------------------- -----------------------------------------
  Extract               Trích xuất dữ liệu từ CSV và MySQL
  Transform             Chuẩn hóa dữ liệu và kiểu dữ liệu
  Validation            Kiểm tra tính hợp lệ và nhất quán
  Duplicate Detection   Phát hiện bản ghi trùng lặp
  Load                  Nạp dữ liệu vào Target Database
  Data Quality          Đánh giá chất lượng dữ liệu
  Error Handling        Xử lý và lưu dữ liệu lỗi
  Logging               Ghi nhật ký hoạt động
  Idempotency           Chạy lại ETL mà không tạo dữ liệu trùng
  Reporting             Tạo báo cáo kết quả ETL

## 2. Kiến trúc tổng thể

### 2.1. Mô hình xử lý

``` text
SOURCE DATA
  ├── students.csv
  └── MySQL etl_source
       ├── majors
       └── source_payments
              |
              v
           EXTRACT
              |
              v
          TRANSFORM
              |
              v
         VALIDATION
           /      \
          v        v
        Valid   Rejected
          |        |
          v        v
          LOAD    Error records
           \       /
            v     v
          TARGET DATABASE
            ├── majors
            ├── students
            ├── payments
            ├── etl_runs
            ├── etl_logs
            ├── etl_rejected_records
            └── etl_quality_reports
```

### 2.2. Nguyên tắc phân chia trách nhiệm

-   **Extract:** đọc dữ liệu nguyên bản từ các nguồn.
-   **Transform:** chuẩn hóa định dạng, giá trị và kiểu dữ liệu.
-   **Validation:** đánh giá dữ liệu có đáp ứng quy tắc kỹ thuật và
    nghiệp vụ hay không.
-   **Load:** ghi dữ liệu hợp lệ vào Target, lưu dữ liệu bị từ chối và
    thông tin kiểm toán.

Không trộn lẫn ba nhiệm vụ Transform, Validation và Load. Transform
không tự ý xóa bản ghi chỉ vì bản ghi đó sai quy tắc nghiệp vụ.

## 3. Thiết kế dữ liệu

### 3.1. Source Database

Database: `etl_source`, chạy trên MySQL 8.4.

  Bảng                Vai trò
  ------------------- --------------------------------------
  `source_payments`   Dữ liệu thanh toán nguồn
  `majors`            Danh mục ngành học dùng để đối chiếu

Dữ liệu sinh viên được đọc trực tiếp từ CSV, không nạp vào Source
Database. Bảng `source_students` đã được xóa theo thiết kế đã thống
nhất.

#### Bảng `source_payments`

  Trường             Kiểu dữ liệu
  ------------------ ---------------
  `payment_id`       VARCHAR(30)
  `student_code`     VARCHAR(8)
  `amount`           DECIMAL(12,2)
  `payment_date`     DATETIME
  `payment_method`   VARCHAR(30)
  `payment_status`   VARCHAR(20)
  `semester`         VARCHAR(10)
  `academic_year`    VARCHAR(9)
  `updated_at`       DATETIME

Số lượng dự kiến: **180 bản ghi**.

#### Bảng `majors`

  Trường           Kiểu dữ liệu
  ---------------- --------------
  `major_code`     VARCHAR(3)
  `major_name`     VARCHAR(100)
  `faculty_code`   VARCHAR(10)
  `faculty_name`   VARCHAR(100)

Danh mục ngành đã thống nhất:

  Mã ngành   Tên ngành
  ---------- ---------------------
  ITC        Công nghệ thông tin
  SWE        Kỹ thuật phần mềm
  NET        Mạng máy tính
  BUS        Quản trị kinh doanh
  ACC        Kế toán
  ELE        Kỹ thuật điện

Bảng `majors` là dữ liệu tham chiếu để kiểm tra mã ngành trong mã sinh
viên. Cần xác minh các giá trị `major_code` trong dữ liệu thực tế trước
khi dùng làm căn cứ Validation, vì kết quả truy vấn đã gửi có một số mã
hiển thị không rõ hoặc có vẻ bị trống.

### 3.2. Source CSV

``` text
data/
└── input/
    ├── students.csv
    ├── payments.csv
    └── majors.csv
```

  File             Vai trò
  ---------------- --------------------------------------
  `students.csv`   Nguồn đầu vào trực tiếp của pipeline
  `payments.csv`   File seed dữ liệu ban đầu cho MySQL
  `majors.csv`     File seed dữ liệu ban đầu cho MySQL

Pipeline chính chỉ đọc `students.csv` trực tiếp. Thanh toán và danh mục
ngành được đọc từ MySQL, không đọc lại hai file seed.

Số lượng dự kiến:

-   `students.csv`: 60 sinh viên.
-   `payments.csv`: 180 thanh toán.
-   `majors.csv`: 6 ngành học.

CSV được lưu UTF-8 BOM. Khi đọc bằng Pandas, sử dụng
`encoding="utf-8-sig"`.

Ví dụ:

``` python
pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False,
)
```

### 3.3. Target Database

Database: `etl_target`.

  Bảng                     Chức năng
  ------------------------ -----------------------------------
  `majors`                 Danh mục ngành học ở Target
  `students`               Dữ liệu sinh viên sau ETL
  `payments`               Dữ liệu thanh toán sau ETL
  `etl_runs`               Thông tin từng lần chạy ETL
  `etl_logs`               Nhật ký xử lý
  `etl_rejected_records`   Bản ghi bị từ chối và nguyên nhân
  `etl_quality_reports`    Báo cáo chất lượng dữ liệu

Vai trò:

-   `students`, `payments`: dữ liệu nghiệp vụ đã xử lý.
-   `majors`: dữ liệu tham chiếu ở Target.
-   `etl_runs`: theo dõi từng lần chạy pipeline.
-   `etl_logs`: lưu sự kiện và thông báo xử lý.
-   `etl_rejected_records`: lưu dữ liệu không đạt yêu cầu cùng nguyên
    nhân.
-   `etl_quality_reports`: lưu thống kê chất lượng dữ liệu.

### 3.4. Quy tắc reset dữ liệu

Khi chạy thử nghiệm, chỉ xóa dữ liệu ở Target; không xóa Source.

SQL reset đã thống nhất:

``` sql
SET FOREIGN_KEY_CHECKS=0;

TRUNCATE TABLE payments;
TRUNCATE TABLE students;
TRUNCATE TABLE etl_logs;
TRUNCATE TABLE etl_rejected_records;
TRUNCATE TABLE etl_quality_reports;
TRUNCATE TABLE etl_runs;

SET FOREIGN_KEY_CHECKS=1;
```

Thông thường giữ lại `etl_target.majors` để tránh phải seed lại dữ liệu
tham chiếu. Không truncate `etl_source` hoặc các bảng nguồn.

## 4. Quy ước nghiệp vụ sinh viên

### 4.1. Cấu trúc Student ID

Định dạng đã chốt:

``` text
YYMAJORNNN
```

Ví dụ: `26ITC001`.

  Thành phần   Ý nghĩa                   Ví dụ
  ------------ ------------------------- -------
  `YY`         Hai chữ số năm nhập học   26
  `MAJOR`      Mã ngành gồm 3 ký tự      ITC
  `NNN`        Số thứ tự sinh viên       001

Regex:

``` regex
^[0-9]{2}[A-Z]{3}[0-9]{3}$
```

Quy tắc:

1.  Tổng độ dài là 8 ký tự.
2.  Năm nhập học được phép từ 2024 đến 2029.
3.  Mã ngành phải thuộc danh mục ITC, SWE, NET, BUS, ACC, ELE.
4.  Số thứ tự từ `001` đến `999`.
5.  Số thứ tự độc lập theo từng ngành và khóa nhập học.

Ví dụ:

  Student ID   Nhận xét
  ------------ -------------------------------
  `26ITC001`   Đúng cấu trúc
  `25SWE003`   Đúng cấu trúc
  `27BUS004`   Đúng cấu trúc
  `26XYZ001`   Mã ngành không thuộc danh mục
  `30ITC001`   Năm ngoài phạm vi
  `26ITC01`    Sai cấu trúc

### 4.2. Đối chiếu thông tin sinh viên

Không chỉ kiểm tra Regex, Validation phải so sánh mã sinh viên với các
trường khai báo trong CSV.

  Student ID     Enrollment Year Major Code   Kết quả
  ------------ ----------------- ------------ -----------------------
  `26ITC001`                2026 ITC          Nhất quán
  `26ITC002`                2025 ITC          Không nhất quán năm
  `26SWE003`                2026 ITC          Không nhất quán ngành

Các lỗi cần phát hiện:

-   Student ID sai định dạng.
-   Năm trong ID khác năm khai báo.
-   Mã ngành trong ID khác mã ngành khai báo.
-   Mã ngành không tồn tại trong `majors`.
-   Năm nhập học ngoài khoảng 2024--2029.
-   Student ID bị trùng.
-   Trường bắt buộc bị thiếu.

Các trường hợp trên thuộc Validation, không phải Transform.

## 5. Công nghệ và môi trường

### 5.1. Công nghệ

  Thành phần              Công nghệ
  ----------------------- ----------------------
  Hệ điều hành            CachyOS Linux
  Ngôn ngữ                Python
  Quản lý môi trường      uv
  Database                MySQL 8.4
  Database runtime        Docker
  Data processing         Pandas
  Database connection     SQLAlchemy + PyMySQL
  Environment variables   python-dotenv
  Data validation         Pydantic
  Testing                 pytest

### 5.2. Dependencies

Các thư viện đã thống nhất:

``` text
pandas
sqlalchemy
pymysql
python-dotenv
pydantic
email-validator
pytest
```

Người dùng đã cài dependencies bằng `uv pip install`. Không cần gỡ và
cài lại chỉ để chuyển sang `uv add`.

-   `uv pip install`: cài package vào môi trường hiện tại.
- `uv add`: khai báo dependency trong `../pyproject.toml` và cập nhật
  lockfile.

### 5.3. Docker và MySQL

Container đang sử dụng:

``` text
Container: etl-mysql
Image: mysql:8.4
Host port: 3307
Container port: 3306
```

Hai container cũ `endthht-mysql-source` và `endthht-mysql-target` đã
dừng. Giữ nguyên, không xóa nếu chưa có lý do.

### 5.4. Cấu hình `../.env`

Tên biến mật khẩu đã thống nhất là `MYSQL_ROOT_PASSWORD`, không phải
`MYSQL_PASSWORD`.

``` env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3307
MYSQL_USER=root
MYSQL_ROOT_PASSWORD=your_password

SOURCE_DATABASE=etl_source
TARGET_DATABASE=etl_target
```

Không đưa `../.env` lên Git. File `.env.example` chỉ chứa tên biến và giá
trị mẫu, không chứa mật khẩu thật.

## 6. Cấu trúc source code mục tiêu

Cấu trúc định hướng:

``` text
THHTLab2ETL/
│
├── data/
│   ├── input/
│   │   ├── students.csv
│   │   ├── payments.csv
│   │   └── majors.csv
│   └── output/
│
├── sql/
│   ├── source_schema.sql
│   └── target_schema.sql
│
├── src/
│   ├── __init__.py
│   ├── extract/
│   │   ├── __init__.py
│   │   ├── csv_extractor.py
│   │   └── mysql_extractor.py
│   ├── transform/
│   │   ├── __init__.py
│   │   ├── student_transformer.py
│   │   ├── payment_transformer.py
│   │   └── major_transformer.py
│   ├── validation/
│   │   ├── __init__.py
│   │   ├── student_validator.py
│   │   ├── payment_validator.py
│   │   ├── major_validator.py
│   │   └── duplicate_detector.py
│   ├── load/
│   │   ├── __init__.py
│   │   ├── student_loader.py
│   │   ├── payment_loader.py
│   │   └── major_loader.py
│   ├── quality/
│   │   ├── __init__.py
│   │   └── quality_reporter.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── logger.py
│   │   └── reset_database.py
│   └── main.py
│
├── tests/
│   ├── __init__.py
│   ├── test_extract.py
│   ├── test_transform.py
│   ├── test_validation.py
│   ├── test_load.py
│   └── test_pipeline.py
│
├── logs/
├── .env
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
├── requirements.txt
└── README.md
```

Đây là cấu trúc mục tiêu, không có nghĩa tất cả file đã được tạo. Các
thư mục và module sẽ được bổ sung theo từng giai đoạn.

## 7. Thiết kế chức năng từng module

### 7.1. Extract

Nhiệm vụ:

-   Đọc CSV sinh viên.
-   Đọc danh mục ngành từ MySQL.
-   Đọc thanh toán từ MySQL.
-   Giữ dữ liệu gốc, chưa sửa đổi.
-   Gắn thông tin nguồn như tên file và số dòng CSV.

Các hàm dự kiến:

``` python
extract_students()
extract_majors()
extract_payments()
```

Kết quả là ba DataFrame:

``` python
students: pd.DataFrame
majors: pd.DataFrame
payments: pd.DataFrame
```

### 7.2. Transform

Nhiệm vụ:

-   Chuẩn hóa khoảng trắng.
-   Chuẩn hóa chữ hoa/chữ thường.
-   Chuyển đổi kiểu dữ liệu.
-   Chuẩn hóa định dạng ngày giờ.
-   Chuẩn hóa giá trị chuỗi.

Các hàm dự kiến:

``` python
transform_students()
transform_payments()
transform_majors()
```

Ví dụ:

  Dữ liệu ban đầu   Sau Transform
  ----------------- -----------------
  `itc`             `ITC`
  `bank_transfer`   `BANK_TRANSFER`
  `26ITC001`        `26ITC001`
  `2025-2026`       `2025-2026`

Lưu ý:

-   Không tự ý loại bỏ bản ghi sai nghiệp vụ.
-   Tiền nên giữ kiểu `Decimal`, tránh mất độ chính xác do `float`.
-   Ngày tháng cần được chuyển đổi có kiểm soát.
-   Nếu không thể chuyển đổi kiểu dữ liệu, cần giữ đủ thông tin để
    Validation ghi nhận lỗi thay vì âm thầm bỏ dữ liệu.
-   Nên bảo toàn dữ liệu gốc hoặc thông tin nguồn để có thể truy vết.

Cấu trúc dự kiến:

``` text
src/transform/
├── __init__.py
├── student_transformer.py
├── payment_transformer.py
└── major_transformer.py
```

### 7.3. Validation

Validation quyết định bản ghi hợp lệ hay bị từ chối.

**Student validation:**

-   Student ID đúng Regex.
-   Năm nhập học thuộc 2024--2029.
-   Mã ngành tồn tại.
-   Năm trong ID khớp năm khai báo.
-   Mã ngành trong ID khớp mã ngành khai báo.
-   Trường bắt buộc đầy đủ.
-   Student ID duy nhất.

**Payment validation:**

-   `payment_id` hợp lệ và duy nhất.
-   `student_code` tồn tại trong danh sách sinh viên.
-   `amount` là số hợp lệ và đáp ứng quy tắc nghiệp vụ.
-   `payment_date` hợp lệ.
-   `payment_method` thuộc danh sách cho phép.
-   `payment_status` thuộc danh sách cho phép.
-   `semester` và `academic_year` hợp lệ.

Danh sách giá trị được phép phải căn cứ vào dữ liệu và yêu cầu Lab.
Không tự suy đoán thêm giá trị chưa được thống nhất.

**Major validation:**

-   `major_code` không trống.
-   Mã ngành có độ dài 3 ký tự.
-   Mã ngành duy nhất.
-   Tên ngành và thông tin khoa đầy đủ.

**Duplicate Detection:**

-   Phát hiện trùng Student ID.
-   Phát hiện trùng Payment ID.
-   Có thể kiểm tra trùng nghiệp vụ theo tổ hợp trường nếu yêu cầu Lab
    quy định.

Một bản ghi có thể có nhiều lỗi. Hệ thống nên lưu tất cả lỗi phát hiện
được, không chỉ lỗi đầu tiên.

Kết quả Validation cần tách thành:

``` text
Valid records
Rejected records
Validation errors
```

### 7.4. Load

Nhiệm vụ:

-   Nạp sinh viên hợp lệ vào `etl_target.students`.
-   Nạp thanh toán hợp lệ vào `etl_target.payments`.
-   Đồng bộ danh mục ngành vào `etl_target.majors`.
-   Lưu bản ghi bị từ chối.
-   Lưu nhật ký.
-   Lưu thống kê lần chạy.

Định danh dữ liệu:

-   `student_id` là khóa định danh sinh viên.
-   `payment_id` là khóa định danh thanh toán.

Cần có transaction để kiểm soát tình trạng chỉ ghi được một phần dữ liệu
khi xảy ra lỗi. Cần thiết kế idempotency để chạy lại pipeline không tạo
bản ghi trùng.

### 7.5. Logging

Các sự kiện đề xuất:

``` text
ETL_STARTED
EXTRACT_COMPLETED
TRANSFORM_COMPLETED
VALIDATION_COMPLETED
LOAD_COMPLETED
ETL_FINISHED
ETL_FAILED
```

Thông tin log:

-   Run ID.
-   Thời gian.
-   Tên module.
-   Mức độ log.
-   Nội dung sự kiện.
-   Số bản ghi xử lý.
-   Thông tin lỗi nếu xảy ra.

### 7.6. Data Quality Report

Các chỉ số đề xuất:

  Chỉ số              Ý nghĩa
  ------------------- -------------------------
  Total records       Tổng số bản ghi đầu vào
  Valid records       Số bản ghi hợp lệ
  Rejected records    Số bản ghi bị từ chối
  Duplicate records   Số bản ghi trùng
  Completeness        Mức độ đầy đủ dữ liệu
  Validity            Tỷ lệ dữ liệu hợp lệ
  Uniqueness          Mức độ duy nhất
  Consistency         Mức độ nhất quán

Ví dụ định dạng báo cáo:

``` text
ETL RUN REPORT
-------------------------
Students extracted: 60
Payments extracted: 180
Majors extracted: 6

Students valid: ...
Students rejected: ...

Payments valid: ...
Payments rejected: ...

Duplicates: ...

ETL Status: ...
```

Các số liệu chưa được kiểm thử phải để trống hoặc đánh dấu chưa xác
định, không điền số giả định.

## 8. Trạng thái triển khai

  -----------------------------------------------------------------------
  Giai đoạn               Trạng thái              Ghi chú
  ----------------------- ----------------------- -----------------------
  Chuẩn bị môi trường     Hoàn thành              Docker, MySQL, Python
                                                  environment

  Database schema và dữ   Hoàn thành              Source và Target đã
  liệu mẫu                                        tạo; dữ liệu seed đã
                                                  import

  Extract                 Đã xây dựng phần chính  CSV sinh viên đã đọc
                                                  được 60 dòng; cần xác
                                                  nhận kết quả cuối của
                                                  cả ba nguồn

  Transform               Đang thiết kế           Đã xác định ba
                                                  Transformer

  Validation              Chưa triển khai         Chưa có validator hoàn
                                                  chỉnh

  Load                    Chưa triển khai         Chưa tích hợp ghi dữ
                                                  liệu nghiệp vụ

  Logging và Data Quality Chưa triển khai hoàn    Bảng Target đã có
                          chỉnh                   

  Testing                 Chưa triển khai đầy đủ  Cần unit và integration
                                                  tests

  Apache Hop              Chưa triển khai         Giai đoạn sau Python

  AWS Glue                Chưa triển khai         Giai đoạn sau Python

  So sánh và báo cáo      Chưa triển khai         Thực hiện sau khi có
                                                  kết quả ba giải pháp
  -----------------------------------------------------------------------

## 9. Lộ trình phát triển

### Giai đoạn 1 -- Hoàn thiện Extract

-   Xác nhận kết nối MySQL.
-   Xác nhận số lượng dữ liệu.
-   Kiểm tra tên cột và kiểu dữ liệu.
-   Xác nhận kết quả dự kiến: 60 sinh viên, 6 ngành, 180 thanh toán.

### Giai đoạn 2 -- Transform

-   Viết `student_transformer.py`.
-   Viết `payment_transformer.py`.
-   Viết `major_transformer.py`.
-   Kiểm thử riêng từng Transformer.
-   Kiểm tra kiểu dữ liệu, số dòng và khả năng truy vết dữ liệu nguồn.

### Giai đoạn 3 -- Validation

-   Kiểm tra Student ID.
-   Đối chiếu năm nhập học và mã ngành.
-   Kiểm tra dữ liệu thanh toán.
-   Kiểm tra danh mục ngành.
-   Phát hiện trùng lặp.
-   Sinh danh sách lỗi chi tiết.

### Giai đoạn 4 -- Load

-   Thiết kế thao tác ghi Target.
-   Ghi dữ liệu hợp lệ.
-   Ghi dữ liệu bị từ chối.
-   Xây dựng transaction.
-   Đảm bảo idempotency.

### Giai đoạn 5 -- Logging và Data Quality

-   Quản lý Run ID.
-   Ghi nhật ký.
-   Tạo báo cáo chất lượng.
-   Xử lý lỗi toàn pipeline.

### Giai đoạn 6 -- Testing

-   Unit tests.
-   Integration tests.
-   Kiểm thử dữ liệu sai.
-   Kiểm thử dữ liệu trùng.
-   Kiểm thử chạy lại pipeline.
-   Kiểm thử lỗi kết nối và lỗi ghi dữ liệu.

### Giai đoạn 7 -- Hoàn thiện Python ETL

-   Tích hợp `main.py`.
-   Chạy toàn bộ pipeline.
-   Kiểm tra dữ liệu Target.
-   Hoàn thiện README và hướng dẫn chạy.
-   Lưu kết quả kiểm thử và ảnh minh chứng.

### Giai đoạn 8 -- Apache Hop

-   Xây dựng lại pipeline.
-   Tái sử dụng quy tắc nghiệp vụ.
-   Kiểm thử với cùng dữ liệu đầu vào.
-   Ghi nhận cấu hình, kết quả và khó khăn triển khai.

### Giai đoạn 9 -- AWS Glue

-   Thiết kế kiến trúc cloud.
-   Triển khai ETL job.
-   Kiểm thử cùng bộ dữ liệu và quy tắc.
-   Ghi nhận tài nguyên và chi phí phù hợp phạm vi Lab.

### Giai đoạn 10 -- So sánh và báo cáo

-   So sánh kiến trúc.
-   So sánh độ phức tạp triển khai.
-   So sánh hiệu năng.
-   So sánh khả năng mở rộng.
-   So sánh khả năng bảo trì và vận hành.
-   Đưa ra kết luận.

## 10. Tiêu chí so sánh ba giải pháp

  -----------------------------------------------------------------------
  Tiêu chí          Python            Apache Hop        AWS Glue
  ----------------- ----------------- ----------------- -----------------
  Chi phí           Môi trường local  On-premises       Cloud

  Khả năng tùy      Cao, theo code    Theo workflow     Theo job và dịch
  chỉnh                                                 vụ

  Độ phức tạp triển Theo code và môi  Theo cấu hình     Theo cloud
  khai              trường            workflow          infrastructure

  Data validation   Tự xây dựng       Pipeline steps    Spark/Python
                                                        logic

  Logging           Python logging    Workflow logging  CloudWatch

  Khả năng mở rộng  Phụ thuộc thiết   Phụ thuộc hạ tầng Cloud managed
                    kế và hạ tầng                       

  Bảo trì           Theo source code  Theo workflow     Theo job và cấu
                                                        hình
  -----------------------------------------------------------------------

Để so sánh công bằng, cả ba giải pháp phải dùng:

-   Cùng dữ liệu đầu vào.
-   Cùng quy tắc Validation.
-   Cùng quy tắc phát hiện trùng.
-   Cùng yêu cầu đầu ra.
-   Cùng cách thống kê kết quả.
-   Điều kiện môi trường đo hiệu năng được ghi nhận rõ ràng.

## 11. Những vấn đề cần xác nhận và kiểm soát

1.  **Mã ngành trong Source:** xác minh các giá trị `major_code` bằng
    truy vấn chính xác, ví dụ dùng `HEX(major_code)`, trước khi dùng làm
    căn cứ Validation.
2.  **Cấu trúc CSV sinh viên:** xác nhận header và các trường thực tế để
    thiết kế Transformer đúng.
3.  **Kiểu dữ liệu tiền:** sử dụng `Decimal`, tránh chuyển đổi qua
    `float`.
4.  **Ngày tháng:** xử lý giá trị không hợp lệ có kiểm soát, không âm
    thầm bỏ dữ liệu.
5.  **Duplicate:** phân biệt bản ghi trùng hoàn toàn với bản ghi cùng
    khóa nhưng khác nội dung.
6.  **Idempotency:** xác định cách xử lý bản ghi đã tồn tại trong Target
    khi chạy lại.
7.  **Run tracking:** mỗi lần chạy có Run ID riêng để truy vết dữ liệu
    và lỗi.
8.  **Bảo toàn dữ liệu nguồn:** không sửa trực tiếp Source trong các
    bước Transform và Validation.

## 12. Quy ước làm việc

Để tránh phát sinh lỗi dây chuyền:

1.  Chỉ triển khai một module tại một thời điểm.
2.  Mỗi module phải có code hoàn chỉnh và giải thích trách nhiệm từng
    hàm.
3.  Chạy kiểm thử riêng module trước khi tích hợp.
4.  Kiểm tra kết quả thực tế, không chỉ dựa vào việc chương trình không
    báo lỗi.
5.  Chỉ chuyển sang module tiếp theo khi module hiện tại đã được xác
    nhận.
6.  Không tự ý thay đổi quy ước Student ID, cấu trúc Source hoặc kiến
    trúc đã thống nhất.
7.  Khi thay đổi schema, cập nhật code và tài liệu liên quan.
8.  Không xóa dữ liệu Source khi reset môi trường thử nghiệm.

## 13. Điểm tiếp tục hiện tại

Giai đoạn tiếp theo là **Transform**.

Cấu trúc cần triển khai:

``` text
src/transform/
├── __init__.py
├── student_transformer.py
├── payment_transformer.py
└── major_transformer.py
```

Trước khi viết code cần hoàn tất hai xác nhận:

-   Kiểm tra chính xác `major_code` trong MySQL Source.
-   Kiểm tra header và một số dòng đầu của `students.csv`.

Sau đó triển khai và kiểm thử lần lượt ba Transformer. Không thay đổi dữ
liệu Source.

------------------------------------------------------------------------

## Kết luận

Lab hướng tới một hệ thống Python ETL có đầy đủ quy trình Extract →
Transform → Validation → Load, kèm kiểm soát chất lượng dữ liệu,
logging, xử lý lỗi và khả năng chạy lại an toàn.

Sau khi Python ETL hoàn thiện, cùng thiết kế nghiệp vụ và bộ dữ liệu sẽ
được dùng để triển khai Apache Hop và AWS Glue. Cuối cùng, ba phương
pháp được so sánh theo cùng tiêu chí về kiến trúc, độ phức tạp, hiệu
năng, khả năng mở rộng và bảo trì.

Tài liệu này là bản định hướng tổng thể; trạng thái từng module cần được
cập nhật theo kết quả triển khai và kiểm thử thực tế.
