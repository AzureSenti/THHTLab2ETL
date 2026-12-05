# Apache Hop – Kết quả triển khai và kiểm chứng

**Ngày kiểm chứng:** 2026-12-05

**Môi trường:** Docker Compose project `thhtlab2etl`, MySQL container `etl-mysql`, Apache Hop Web 2.20.0 container `etl-hop-web`, Hop project `thhtlab2etl`, environment `local`, run configuration `local`.

> Checklist kiểm tra và chụp ảnh minh chứng: `docs/evidence/README.md`. Kết quả mẫu của lần chạy `run_id = 18`: `docs/evidence/run-18-evidence.md`; output SQL thô: `docs/evidence/sql-verification-output.txt`.

## 1. Thành phần đã triển khai

| Thành phần | Đường dẫn |
|---|---|
| Start run | `hop/projects/thhtlab2etl/pipelines/00_start_run.hpl` |
| Load majors | `hop/projects/thhtlab2etl/pipelines/10_load_majors.hpl` |
| Load students | `hop/projects/thhtlab2etl/pipelines/20_load_students.hpl` |
| Load payments | `hop/projects/thhtlab2etl/pipelines/30_load_payments.hpl` |
| Orchestration workflow | `hop/projects/thhtlab2etl/workflows/etl_apache_hop.hwf` |
| Kết nối nguồn | `hop/projects/thhtlab2etl/metadata/rdbms/etl_source.json` |
| Kết nối đích | `hop/projects/thhtlab2etl/metadata/rdbms/etl_target.json` |
| JDBC driver | `hop/jdbc/mysql-connector-j-9.4.0.jar` |

## 2. Cách chạy

```bash
docker exec etl-hop-web sh -c \
  '/usr/local/tomcat/webapps/ROOT/hop-run.sh \
   -j=thhtlab2etl -e=local -r=local \
   -f=/hop/projects/thhtlab2etl/workflows/etl_apache_hop.hwf -l=MINIMAL'
```

Khi chạy thành công, log kết thúc bằng:

```text
etl_apache_hop - Finished action [Success] (result=[true])
etl_apache_hop - Workflow execution finished
HopRun exit.
```

## 3. Kết quả chạy thành công

Hai lần chạy liên tiếp (run_id 8 và 9) cho cùng kết quả:

| Chỉ số | Giá trị |
|---|---:|
| `source_count` | 246 |
| `accepted_count` | 228 |
| `warning_count` | 0 |
| `rejected_count` | 18 |
| `loaded_count` | 228 |
| `run_status` | SUCCESS |

Sau khi bổ sung cơ chế phân giải biến môi trường cho Hop Web UI (mục 7), chạy lại workflow cho kết quả `run_id = 17` với đúng các chỉ số trên; target vẫn giữ `majors = 6`, `students = 48`, `payments = 174` và 0 vi phạm khóa ngoại.

Chi tiết theo dataset:

| Dataset | Tổng | Hợp lệ | Bị từ chối | Trùng |
|---|---:|---:|---:|---:|
| majors | 6 | 6 | 0 | 0 |
| students | 60 | 48 | 12 | 4 |
| payments | 180 | 174 | 6 | 0 |

Kiểm tra target sau hai lần chạy:

```text
majors   = 6
students = 48
payments = 174
```

Không có bản ghi vi phạm khóa ngoại:

```text
students -> majors  : 0 vi phạm
payments -> students: 0 vi phạm
```

## 4. Logging và quality report

Workflow ghi 5 log event tương đương Python ETL vào `etl_logs`:

```text
EXTRACT    | Trích xuất hoàn tất: students=60, majors=6, payments=180 (tổng=246).
VALIDATION | Xác thực hoàn tất: hợp lệ=228, bị từ chối=18.
LOAD       | Nạp dữ liệu hoàn tất: đã nạp=228, bản ghi từ chối đã lưu=18.
QUALITY    | Đã lưu 9 chỉ số chất lượng dữ liệu.
PIPELINE   | Pipeline Apache Hop hoàn tất (SUCCESS).
```

9 chỉ số trong `etl_quality_reports`:

| Metric | Giá trị |
|---|---:|
| overall_total_records | 246.00 |
| overall_valid_records | 228.00 |
| overall_rejected_records | 18.00 |
| overall_validity_rate | 92.68 |
| duplicate_records | 4.00 |
| majors_validity_rate | 100.00 |
| students_validity_rate | 80.00 |
| payments_validity_rate | 96.67 |
| validation_error_summary | 19.00 |

Đối chiếu Python ETL trên cùng dữ liệu:

```text
total_error_messages = 19
students_errors      = 13
payments_errors      = 6
majors_errors        = 0
```

## 5. Kiểm chứng nhánh lỗi

Đã chạy một workflow test trỏ tới pipeline không tồn tại. Kết quả:

```text
Finished action [Load majors] (result=[false])
Starting action [Mark run FAILED]
Finished action [Mark run FAILED] (result=[true])
ERROR: Apache Hop ETL workflow failed. See etl_logs/etl_runs for details.
```

Bản ghi tương ứng trong `etl_runs`:

```text
run_id = 10
run_status = FAILED
source_count = 0
accepted_count = 0
rejected_count = 0
loaded_count = 0
```

Log lỗi trong `etl_logs`:

```text
PIPELINE | ERROR | Workflow Apache Hop thất bại.
```

## 6. Ghi chú tương đương và giới hạn

- Transform/validation của Hop bám theo đúng quy tắc Python: chuẩn hóa chuỗi, kiểm tra trường bắt buộc, định dạng `student_id`, năm nhập học, đối chiếu năm/ngành, email, số điện thoại, ngày tháng, số tiền, duplicate và tham chiếu major/student.
- Bản ghi lỗi được lưu vào `etl_rejected_records` với `record_data` JSON và `reject_reason` giống cấu trúc Python.
- Load dùng `InsertUpdate` (UPSERT) nên chạy lại không nhân đôi dữ liệu nghiệp vụ.
- Việc kiểm tra `major` tồn tại và `student` tồn tại trong Hop dùng `DBLookup` trên target database. Với bộ dữ liệu thử nghiệm hiện tại, kết quả trùng khớp Python (kiểm tra trên tập valid của cùng lần chạy). Nếu cần mô phỏng tuyệt đối theo từng lần chạy trong kịch bản incremental, có thể bổ sung bảng tạm hoặc truyền danh sách valid codes giữa các pipeline.
- `validation_error_summary` trong Hop lấy từ JSON `validation_errors` của rejected records; giá trị tổng và theo dataset khớp Python. Phần `details.by_type` chi tiết theo từng câu lỗi không được tái tạo đầy đủ như Python.
- AWS Glue/cloud không nằm trong phạm vi triển khai và kiểm chứng của bài Lab.

## 7. Troubleshooting: chạy từ Hop Web UI báo biến chưa phân giải

**Hiện tượng:**

```text
Failed to parse the host:port pair '${ETL_DB_HOST}:${ETL_DB_PORT}'
Error connecting to database [${ETL_TARGET_DATABASE}]
```

**Nguyên nhân:** phiên Hop Web UI chạy với environment rỗng (chưa chọn `local`), nên các biến trong `hop/environments/local.json` không được nạp.

**Cách khắc phục đã áp dụng:**

1. Chọn environment `local` trên thanh công cụ của Hop Web trước khi Run.
2. `hop-init` tạo sẵn lifecycle environment `local` và bật `HOP_IMPORT_ENVIRONMENT_VARIABLES=Y`.
3. `docker-compose.yaml` truyền sẵn các biến `ETL_DB_HOST`, `ETL_DB_PORT`, `ETL_DB_USER`, `ETL_DB_PASSWORD`, `ETL_SOURCE_DATABASE`, `ETL_TARGET_DATABASE`, `DATA_INPUT_FOLDER` vào container `hop-web`. Khi environment không được chọn, Hop phân giải `${VAR}` từ biến môi trường OS.
4. Sau khi thêm/sửa lifecycle environment, khởi động lại `hop-web` để UI nạp lại danh sách environment:

   ```bash
   docker compose restart hop-web
   ```

**Kiểm chứng:** chạy `00_start_run.hpl` khi `local.json` chỉ còn các biến database name và truyền `ETL_DB_*` bằng biến môi trường OS — pipeline kết nối MySQL và tạo `etl_runs` thành công.
