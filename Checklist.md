# THHTLab2ETL – PROJECT PROGRESS CHECKLIST

> **Mục đích:** Theo dõi tiến độ triển khai dự án ETL, phân công công việc và kiểm soát các hạng mục cần hoàn thành.
>
> **Phạm vi:** Python ETL, Apache Hop (On-premises).
>
> **Thị trường dữ liệu:** Mô phỏng dữ liệu sinh viên, ngành học và thanh toán học phí.

**Quy ước trạng thái**

- [x] Đã hoàn thành và đã kiểm tra.
- [ ] Chưa hoàn thành hoặc chưa xác nhận.
- [~] Đang thực hiện / cần hoàn thiện thêm.

**Xác minh gần nhất:** 2026-12-05 – đã chạy `test_extract`, `test_transform`, `test_validation`, `test_load`, `test_tracking_and_quality`, chạy `src.main` hai lần liên tiếp, và chạy workflow Apache Hop `etl_apache_hop.hwf` hai lần liên tiếp trên Docker MySQL `etl-mysql`. Kết quả cả hai giải pháp: 246 bản ghi nguồn, 228 hợp lệ, 18 bị từ chối; số bản ghi Target giữ nguyên sau hai lần chạy (majors 6, students 48, payments 174) và không có vi phạm khóa ngoại.

---

# 1. Khởi tạo dự án và môi trường

## 1.1. Cấu trúc dự án

- [x] Khởi tạo repository dự án.
- [x] Xây dựng cấu trúc thư mục cơ bản.
- [x] Phân chia các module Extract, Transform, Validation và Load.
- [x] Tạo thư mục dữ liệu đầu vào `data/input`.
- [x] Tạo thư mục kiểm thử `tests`.
- [x] Tạo các package `__init__.py` cần thiết.

## 1.2. Môi trường phát triển

- [x] Sử dụng Python làm ngôn ngữ chính.
- [x] Sử dụng `uv` để quản lý môi trường Python.
- [x] Cài đặt các thư viện cần thiết:
  - [x] pandas
  - [x] SQLAlchemy
  - [x] PyMySQL
  - [x] python-dotenv
  - [x] pydantic
  - [x] email-validator
  - [x] pytest
- [x] Cấu hình biến môi trường bằng `.env`.
- [x] Cấu hình `.gitignore`.
- [ ] Kiểm tra quy trình cài đặt dự án trên một môi trường máy tính khác.

## 1.3. Docker và MySQL

- [x] Cấu hình MySQL 8.4 chạy bằng Docker.
- [x] Tạo container `etl-mysql`.
- [x] Ánh xạ cổng MySQL 3306 trong container ra cổng 3307 trên máy host.
- [x] Cấu hình thông tin kết nối trong `.env`.
- [x] Tạo database `etl_source`.
- [x] Tạo database `etl_target`.
- [x] Tạo các bảng dữ liệu nguồn.
- [x] Tạo các bảng dữ liệu đích.
- [x] Kiểm tra khả năng khởi động lại container và giữ nguyên dữ liệu.
- [ ] Kiểm tra việc khởi tạo database và schema trên máy mới.

**Tiêu chí nghiệm thu:**
- Docker container hoạt động ổn định.
- Python kết nối thành công đến cả hai database.
- Các bảng cần thiết tồn tại đúng schema.

---

# 2. Chuẩn bị dữ liệu nguồn

## 2.1. Dataset CSV

- [x] Chuẩn bị `students.csv`.
- [x] Chuẩn bị `majors.csv`.
- [x] Chuẩn bị `payments.csv`.
- [x] Kiểm tra encoding UTF-8 BOM.
- [x] Xác định số lượng dữ liệu đầu vào:
  - [x] 60 sinh viên.
  - [x] 6 ngành học.
  - [x] 180 giao dịch thanh toán.
- [x] Xác định vai trò của từng file CSV.

## 2.2. Quy tắc mã sinh viên

- [x] Chốt định dạng `YYMAJORNNN`.
- [x] Quy định `YY` là hai chữ số của năm nhập học.
- [x] Quy định `MAJOR` là mã ngành gồm ba chữ cái in hoa.
- [x] Quy định `NNN` là số thứ tự từ 001 đến 999.
- [x] Số thứ tự được quản lý riêng theo ngành và khóa nhập học.
- [x] Quy định tổng chiều dài mã sinh viên là 8 ký tự.
- [x] Xác định regex `^[0-9]{2}[A-Z]{3}[0-9]{3}$`.
- [x] Xác định khoảng năm nhập học hợp lệ 2024–2029.
- [x] Xác định danh sách mã ngành hợp lệ: ITC, SWE, NET, BUS, ACC, ELE.
- [x] Quy định đối chiếu năm và mã ngành trong student_id với các trường khai báo.

## 2.3. Nạp dữ liệu vào Source Database

- [x] Tạo bảng `etl_source.majors`.
- [x] Tạo bảng `etl_source.source_payments`.
- [x] Nhập dữ liệu từ `majors.csv` vào `etl_source.majors`.
- [x] Nhập dữ liệu từ `payments.csv` vào `etl_source.source_payments`.
- [x] Xác định `students.csv` được đọc trực tiếp bởi Python ETL, không nhập vào Source Database.
- [x] Kiểm tra số lượng bản ghi sau khi nhập.
- [x] Kiểm tra dữ liệu bị lỗi encoding, sai kiểu hoặc thiếu trường sau khi nhập.

**Số lượng mong đợi:**

| Bảng | Số bản ghi |
|---|---:|
| etl_source.majors | 6 |
| etl_source.source_payments | 180 |
| students.csv | 60 |

**Tiêu chí nghiệm thu:** Source Database có đủ 6 ngành và 180 giao dịch; file sinh viên vẫn được đọc trực tiếp từ CSV.

---

# 3. Thiết kế cơ sở dữ liệu đích

## 3.1. Các bảng Target Database

- [x] Tạo bảng `majors`.
- [x] Tạo bảng `students`.
- [x] Tạo bảng `payments`.
- [x] Tạo bảng `etl_runs`.
- [x] Tạo bảng `etl_logs`.
- [x] Tạo bảng `etl_rejected_records`.
- [x] Tạo bảng `etl_quality_reports`.
- [x] Kiểm tra đầy đủ kiểu dữ liệu, khóa chính và khóa ngoại.
- [x] Kiểm tra quan hệ giữa students và majors.
- [x] Kiểm tra quan hệ giữa payments và students.
- [x] Kiểm tra khả năng truy vấn và thống kê kết quả ETL.

## 3.2. Quản lý trạng thái ETL

- [x] Xác định cấu trúc lưu thông tin mỗi lần chạy trong `etl_runs`.
- [x] Xác định các trạng thái RUNNING, SUCCESS, FAILED.
- [x] Xác định cách lưu thời gian bắt đầu và kết thúc.
- [x] Xác định cách lưu số lượng bản ghi Extract, Valid, Rejected và Loaded.
- [x] Xác định quan hệ giữa một lần chạy và các bản ghi log.

**Tiêu chí nghiệm thu:** Có thể truy vết mỗi lần chạy ETL và xác định được kết quả của lần chạy đó.

---

# 4. Xây dựng Python ETL

## 4.1. Extract – Trích xuất dữ liệu

- [x] Xây dựng `csv_extractor.py`.
- [x] Xây dựng hàm `extract_students()`.
- [x] Xây dựng `mysql_extractor.py`.
- [x] Xây dựng hàm `extract_majors()`.
- [x] Xây dựng hàm `extract_payments()`.
- [x] Xử lý UTF-8 BOM.
- [x] Giữ dữ liệu đầu vào ở dạng chuỗi khi đọc CSV để tránh tự động biến đổi dữ liệu.
- [x] Gắn thông tin `source_file` và `source_row` cho dữ liệu sinh viên.
- [x] Kiểm thử Extract.
- [x] Xuất các hàm thông qua `src/extract/__init__.py`.

**Kết quả kiểm thử đã xác nhận:** 60 sinh viên, 6 ngành và 180 giao dịch được trích xuất.

## 4.2. Transform – Chuẩn hóa dữ liệu

- [x] Xây dựng `student_transformer.py`.
- [x] Chuẩn hóa student_id.
- [x] Chuẩn hóa họ tên và khoảng trắng.
- [x] Chuẩn hóa email.
- [x] Chuẩn hóa số điện thoại.
- [x] Chuẩn hóa mã ngành và trạng thái.
- [x] Chuyển đổi ngày sinh và thời gian cập nhật.
- [x] Xây dựng `major_transformer.py`.
- [x] Chuẩn hóa mã ngành, tên ngành và thông tin khoa.
- [x] Xây dựng `payment_transformer.py`.
- [x] Chuẩn hóa mã giao dịch và mã sinh viên.
- [x] Chuẩn hóa phương thức, trạng thái và học kỳ.
- [x] Chuyển đổi số tiền sang Decimal.
- [x] Chuyển đổi ngày thanh toán và thời gian cập nhật.
- [x] Giữ lại các trường raw phục vụ kiểm tra dữ liệu gốc.
- [x] Kiểm thử Transform.
- [x] Xuất các hàm qua `src/transform/__init__.py`.

**Kết quả kiểm thử đã xác nhận:** Cả ba tập dữ liệu đều giữ nguyên số lượng bản ghi sau Transform.

## 4.3. Validation – Xác thực dữ liệu

- [x] Xây dựng `validation_result.py`.
- [x] Xây dựng cấu trúc `ValidationResult`.
- [x] Xây dựng `major_validator.py`.
- [x] Kiểm tra trường bắt buộc của ngành học.
- [x] Kiểm tra mã ngành hợp lệ.
- [x] Kiểm tra mã ngành trùng lặp.
- [x] Xây dựng `student_validator.py`.
- [x] Kiểm tra trường bắt buộc của sinh viên.
- [x] Kiểm tra định dạng student_id.
- [x] Kiểm tra năm nhập học.
- [x] Đối chiếu năm trong student_id với enrollment_year.
- [x] Đối chiếu mã ngành trong student_id với major_code.
- [x] Kiểm tra mã ngành tồn tại trong danh mục majors.
- [x] Kiểm tra email.
- [x] Kiểm tra số điện thoại.
- [x] Kiểm tra ngày sinh và thời gian cập nhật.
- [x] Kiểm tra student_id trùng lặp.
- [x] Xây dựng `payment_validator.py`.
- [x] Kiểm tra trường bắt buộc của giao dịch.
- [x] Kiểm tra payment_id trùng lặp.
- [x] Kiểm tra student_code tồn tại trong danh sách sinh viên hợp lệ.
- [x] Kiểm tra amount lớn hơn 0.
- [x] Kiểm tra ngày thanh toán và thời gian cập nhật.
- [x] Lưu danh sách lỗi vào `validation_errors`.
- [x] Phân tách dữ liệu hợp lệ và dữ liệu bị từ chối.
- [x] Xuất các hàm qua `src/validation/__init__.py`.
- [x] Kiểm thử Validation.

**Kết quả kiểm thử đã xác nhận:**

| Dataset | Tổng | Hợp lệ | Bị từ chối |
|---|---:|---:|---:|
| Majors | 6 | 6 | 0 |
| Students | 60 | 48 | 12 |
| Payments | 180 | 174 | 6 |

Ghi chú:
- 12 sinh viên bị từ chối do các lỗi dữ liệu được cài đặt trong bộ dữ liệu thử nghiệm.
- 6 giao dịch bị từ chối vì tham chiếu đến hai mã sinh viên không vượt qua Validation.
- Đây là kết quả mong đợi theo dữ liệu thử nghiệm, không tự ý sửa dữ liệu nguồn để làm cho toàn bộ bản ghi hợp lệ.

## 4.4. Load – Nạp dữ liệu

- [x] Xây dựng `mysql_loader.py`.
- [x] Nạp danh mục ngành hợp lệ vào `etl_target.majors`.
- [x] Nạp sinh viên hợp lệ vào `etl_target.students`.
- [x] Nạp giao dịch hợp lệ vào `etl_target.payments`.
- [x] Xác định thứ tự nạp dữ liệu để đảm bảo khóa ngoại.
- [x] Xử lý bản ghi trùng khi nạp.
- [x] Đảm bảo không nạp các bản ghi bị Validation từ chối.
- [~] Xử lý transaction và rollback khi có lỗi (đã dùng transaction theo từng hàm load; chưa có transaction bao trùm toàn pipeline).
- [x] Kiểm tra số lượng bản ghi sau khi nạp.
- [x] Kiểm tra tính toàn vẹn dữ liệu giữa các bảng.

**Tiêu chí nghiệm thu:** Dữ liệu hợp lệ được nạp đúng bảng, không vi phạm khóa ngoại và không nạp dữ liệu bị từ chối.

## 4.5. Error Handling và Logging

- [x] Xây dựng cơ chế bắt lỗi tổng thể.
- [x] Ghi log cho từng giai đoạn Extract, Transform, Validation và Load.
- [x] Ghi nhận thời điểm xảy ra lỗi.
- [x] Ghi nhận tên module hoặc công đoạn xảy ra lỗi.
- [x] Ghi nhận thông tin bản ghi liên quan khi có thể.
- [x] Lưu log vào `etl_target.etl_logs`.
- [x] Lưu dữ liệu bị từ chối vào `etl_target.etl_rejected_records`.
- [x] Lưu báo cáo chất lượng vào `etl_target.etl_quality_reports`.
- [x] Kiểm tra khả năng truy vết lỗi sau khi pipeline kết thúc.

## 4.6. Data Quality và báo cáo

- [x] Xây dựng bộ chỉ số chất lượng dữ liệu.
- [x] Tính tổng số bản ghi đầu vào.
- [x] Tính số bản ghi hợp lệ.
- [x] Tính số bản ghi bị từ chối.
- [x] Tính tỷ lệ hợp lệ.
- [x] Thống kê lỗi theo loại.
- [x] Thống kê lỗi theo dataset.
- [x] Ghi báo cáo vào `etl_quality_reports`.
- [x] Kiểm tra tính chính xác của các chỉ số.

## 4.7. Idempotency – Khả năng chạy lại

- [x] Xác định chiến lược chống nạp trùng.
- [x] Kiểm tra xử lý khi chạy ETL nhiều lần.
- [x] Đảm bảo một bản ghi không bị nhân đôi sau khi chạy lại.
- [x] Kiểm tra xử lý dữ liệu đã tồn tại.
- [ ] Kiểm tra dữ liệu nguồn được cập nhật.
- [ ] Kiểm tra trường hợp pipeline lỗi giữa chừng rồi chạy lại.

**Tiêu chí nghiệm thu:** Chạy lại cùng một tập dữ liệu không làm phát sinh bản ghi trùng hoặc làm sai lệch kết quả.

---

# 5. Hoàn thiện Pipeline và kiểm thử Python ETL

## 5.1. Điều phối Pipeline

- [x] Xây dựng `src/main.py`.
- [x] Kết nối các bước Extract.
- [x] Kết nối các bước Transform.
- [x] Kết nối các bước Validation.
- [x] Kết nối các bước Load.
- [x] Kết nối Logging và Data Quality.
- [x] Quản lý trạng thái mỗi lần chạy.
- [x] Xử lý lỗi và kết thúc pipeline đúng trạng thái.
- [x] In kết quả tổng quan sau khi chạy.

## 5.2. Kiểm thử

- [x] Kiểm thử Transform.
- [x] Kiểm thử Validation.
- [x] Kiểm thử Extract với dữ liệu thực tế trong Docker MySQL.
- [x] Kiểm thử Load.
- [x] Kiểm thử toàn bộ pipeline.
- [x] Kiểm thử dữ liệu thiếu trường.
- [x] Kiểm thử dữ liệu sai định dạng.
- [x] Kiểm thử dữ liệu trùng lặp.
- [x] Kiểm thử dữ liệu tham chiếu không tồn tại.
- [ ] Kiểm thử lỗi kết nối MySQL.
- [ ] Kiểm thử transaction và rollback.
- [x] Kiểm thử chạy lại pipeline.
- [x] Tổng hợp kết quả kiểm thử.

---

# 6. Apache Hop – On-premises ETL

- [x] Tìm hiểu kiến trúc Apache Hop.
- [x] Cài đặt Apache Hop.
- [x] Cấu hình kết nối MySQL Source.
- [x] Cấu hình kết nối MySQL Target.
- [x] Xây dựng pipeline Extract.
- [x] Xây dựng pipeline Transform.
- [x] Xây dựng các bước kiểm tra dữ liệu.
- [x] Xây dựng pipeline xử lý dữ liệu lỗi.
- [x] Xây dựng pipeline Load.
- [x] Cấu hình logging.
- [x] Cấu hình kiểm soát dữ liệu trùng.
- [x] Thực hiện chạy thử với cùng bộ dữ liệu.
- [x] Thu thập kết quả và minh chứng.
- [x] Đánh giá ưu điểm, hạn chế của Apache Hop.

> **Đã thực hiện (2026-12-05):** Dựng Hop Web 2.20.0 bằng Docker tại `http://localhost:8080/ui` (HTTP 200), project `thhtlab2etl`, environment `local`; metadata `etl_source`/`etl_target` dùng host `mysql:3306` trong Docker network. Đã chạy thử pipeline `Table Input` qua `hop-run.sh` với cả hai connection và truy vấn MySQL thành công. Volume MySQL đã được chuyển sang project `thhtlab2etl` và giữ nguyên dữ liệu (source 6 majors / 180 payments; target 6 majors / 48 students / 174 payments).

> **Hoàn thiện pipeline (2026-12-05):** Đã tạo và chạy thành công workflow `etl_apache_hop.hwf` điều phối 4 pipeline: `00_start_run`, `10_load_majors`, `20_load_students`, `30_load_payments`. Kết quả hai lần chạy liên tiếp: `source_count=246`, `accepted_count=228`, `rejected_count=18`, `loaded_count=228`; dữ liệu target giữ nguyên `majors=6`, `students=48`, `payments=174`, không vi phạm khóa ngoại. Workflow ghi `etl_logs`, 9 chỉ số `etl_quality_reports` (tổng 246 / hợp lệ 228 / từ chối 18 / trùng 4 / tỷ lệ 92.68%), cập nhật `etl_runs` SUCCESS và đã kiểm chứng nhánh lỗi chuyển `run_status` sang `FAILED`. Đã bổ sung cơ chế phân giải biến môi trường cho Hop Web UI để tránh lỗi `${ETL_DB_HOST}:${ETL_DB_PORT}` khi chưa chọn environment; chạy lại workflow được `run_id=17` SUCCESS. Minh chứng chi tiết: `docs/apache-hop-verification.md`.

**Tiêu chí nghiệm thu:** Apache Hop thực hiện được quy trình ETL tương đương về mặt nghiệp vụ với Python ETL.

---

# 7. So sánh và đánh giá hai giải pháp

- [ ] Xác định bộ tiêu chí đánh giá thống nhất.
- [ ] So sánh kiến trúc triển khai.
- [ ] So sánh độ phức tạp khi cài đặt.
- [ ] So sánh khả năng xử lý dữ liệu.
- [ ] So sánh khả năng mở rộng.
- [ ] So sánh khả năng xử lý lỗi.
- [ ] So sánh khả năng kiểm soát chất lượng dữ liệu.
- [ ] So sánh khả năng chạy lại và chống trùng.
- [ ] So sánh logging và monitoring.
- [ ] So sánh chi phí triển khai và vận hành.
- [ ] So sánh mức độ phù hợp với hệ thống thực tế.
- [ ] Tổng hợp kết quả thành bảng đánh giá.

---

# 8. Tài liệu và bàn giao

## 8.1. Tài liệu kỹ thuật

- [x] Tài liệu mô tả thiết kế và lộ trình dự án.
- [x] README hướng dẫn thiết lập môi trường và khởi động.
- [x] Tài liệu kiến trúc tổng thể.
- [x] Tài liệu mô tả cơ sở dữ liệu.
- [x] Tài liệu mô tả quy tắc nghiệp vụ.
- [x] Tài liệu mô tả quy trình Validation.
- [x] Tài liệu mô tả quy trình xử lý lỗi.
- [x] Tài liệu hướng dẫn sử dụng pipeline.
- [x] Tài liệu hướng dẫn kiểm thử.
- [x] Tài liệu hướng dẫn triển khai Apache Hop (mục 5.5 và 7.4 trong `README.md`).

## 8.2. Minh chứng

- [ ] Ảnh cấu trúc thư mục dự án.
- [x] Ảnh Docker container hoạt động.
- [x] Ảnh các database và bảng MySQL.
- [x] Ảnh dữ liệu Source sau khi nhập CSV.
- [x] Ảnh kết quả Extract.
- [x] Ảnh kết quả Transform.
- [x] Ảnh kết quả Validation.
- [x] Ảnh dữ liệu hợp lệ trong Target.
- [x] Ảnh dữ liệu bị từ chối.
- [x] Ảnh log và báo cáo chất lượng.
- [x] Ảnh kết quả chạy lại pipeline.
- [~] Ảnh pipeline Apache Hop (có thể chụp trực tiếp trong Hop Web tại `http://localhost:8080/ui`; kết quả CLI và SQL đã được lưu trong tài liệu).
- [x] Bảng tổng hợp kết quả thực nghiệm.

## 8.3. Hoàn thiện repository

- [x] Kiểm tra mã nguồn và loại bỏ file không cần thiết.
- [x] Kiểm tra `.gitignore`.
- [x] Đảm bảo `.env` không được đưa lên Git.
- [x] Đảm bảo có file mẫu `.env.example`.
- [x] Kiểm tra README.
- [ ] Kiểm tra hướng dẫn cài đặt trên máy mới.
- [x] Kiểm tra các lệnh chạy và kiểm thử.
- [ ] Kiểm tra toàn bộ commit và repository.
- [ ] Bàn giao mã nguồn và tài liệu.

---


# 9. Điều kiện hoàn thành dự án

Dự án được xem là hoàn thành khi đáp ứng các điều kiện sau:

- [x] Cả hai giải pháp ETL đều có thể triển khai và chạy thử.
- [x] Cả hai giải pháp sử dụng cùng bộ dữ liệu và quy tắc nghiệp vụ.
- [x] Dữ liệu được Extract, Transform, Validation và Load chính xác.
- [x] Dữ liệu không hợp lệ được phân loại và lưu lại.
- [x] Có logging và báo cáo chất lượng dữ liệu.
- [x] Có cơ chế chống nạp trùng và hỗ trợ chạy lại.
- [x] Có kết quả kiểm thử và minh chứng (đã có cho cả Python ETL và Apache Hop).
- [x] Có bảng so sánh hai giải pháp (mục 9 trong tài liệu thiết kế).
- [x] Có tài liệu cài đặt, triển khai và sử dụng.
- [ ] Repository có thể được thành viên khác thiết lập và chạy theo README.

**Lưu ý:** Checklist phản ánh tiến độ đã xác nhận trong quá trình phát triển. Những hạng mục chưa được kiểm thử hoặc chưa có minh chứng vẫn để trạng thái chưa hoàn thành, kể cả khi phần code có thể đã được viết.