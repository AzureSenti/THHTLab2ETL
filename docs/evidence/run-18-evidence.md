# Minh chứng lần chạy thành công – Apache Hop

**Ngày:** 2026-12-05  
**Môi trường:** Docker Compose `thhtlab2etl` – MySQL `etl-mysql`, Hop Web 2.20.0 `etl-hop-web`  
**Workflow:** `hop/projects/thhtlab2etl/workflows/etl_apache_hop.hwf`  
**Run configuration:** `local`

## 1. Tổng quan lần chạy

| Trường | Giá trị |
|---|---|
| `run_id` | **18** |
| `pipeline_name` | `apache_hop_20261205_110409_554_218967` |
| `run_status` | **SUCCESS** |
| `source_count` | 246 |
| `accepted_count` | 228 |
| `warning_count` | 0 |
| `rejected_count` | 18 |
| `loaded_count` | 228 |
| `started_at` | 2026-12-05 11:04:09 |
| `finished_at` | 2026-12-05 11:04:10 |

Kiểm tra cân đối: `228 + 18 = 246` (accepted + rejected = source).

## 2. Log của workflow

| Step | Level | Message |
|---|---|---|
| EXTRACT | INFO | Trích xuất hoàn tất: students=60, majors=6, payments=180 (tổng=246). |
| VALIDATION | INFO | Xác thực hoàn tất: hợp lệ=228, bị từ chối=18. |
| LOAD | INFO | Nạp dữ liệu hoàn tất: đã nạp=228, bản ghi từ chối đã lưu=18. |
| QUALITY | INFO | Đã lưu 9 chỉ số chất lượng dữ liệu. |
| PIPELINE | INFO | Pipeline Apache Hop hoàn tất (SUCCESS). |

Không có log level `ERROR` cho `run_id = 18`.

## 3. Quality report (9 chỉ số)

| Metric | Giá trị | Chi tiết |
|---|---:|---|
| overall_total_records | 246.00 | majors 6, payments 180, students 60 |
| overall_valid_records | 228.00 | majors 6, payments 174, students 48 |
| overall_rejected_records | 18.00 | majors 0, payments 6, students 12 |
| overall_validity_rate | 92.68 | majors 100.00, payments 96.67, students 80.00 |
| duplicate_records | 4.00 | students 4 |
| majors_validity_rate | 100.00 | 6/6 hợp lệ |
| students_validity_rate | 80.00 | 48/60 hợp lệ, 12 từ chối, 4 trùng |
| payments_validity_rate | 96.67 | 174/180 hợp lệ, 6 từ chối |
| validation_error_summary | 19.00 | students 13, payments 6, majors 0 |

## 4. Bản ghi bị từ chối

| Nguồn | Số bản ghi |
|---|---:|
| students | 12 |
| payments | 6 |
| **Tổng** | **18** |

## 5. Dữ liệu đích sau khi load

| Bảng | Số bản ghi |
|---|---:|
| `etl_target.majors` | 6 |
| `etl_target.students` | 48 |
| `etl_target.payments` | 174 |

## 6. Kiểm tra khóa ngoại

| Kiểm tra | Vi phạm |
|---|---:|
| students không có major tương ứng | 0 |
| payments không có student tương ứng | 0 |

## 7. Kết luận

Lần chạy `run_id = 18` thành công:

- Workflow hoàn tất với `run_status = SUCCESS`.
- Kết quả nghiệp vụ trùng khớp Python ETL: 246 nguồn, 228 hợp lệ, 18 từ chối.
- Dữ liệu đích đúng và không vi phạm khóa ngoại: 6 majors, 48 students, 174 payments.
- Đầy đủ log, rejected records và 9 chỉ số quality report.

## 8. Lệnh tái tạo minh chứng

```bash
docker exec -i etl-mysql mysql -uroot -p1234 \
  --default-character-set=utf8mb4 \
  < docs/evidence/sql-verification.sql
```

Ảnh minh chứng (workflow, log Hop Web, SQL) đặt trong `docs/evidence/screenshots/`.
