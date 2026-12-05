# Minh chứng Apache Hop

Thư mục này gom hướng dẫn kiểm tra, câu lệnh SQL và kết quả thực nghiệm của giải pháp Apache Hop.

## 1. Dấu hiệu workflow đã chạy thành công

Một lần chạy được coi là thành công khi **tất cả** các điều kiện sau đều đúng:

| # | Kiểm tra | Kỳ vọng |
|---|---|---|
| 1 | `etl_runs.run_status` | `SUCCESS` |
| 2 | `source_count` | `246` |
| 3 | `accepted_count` | `228` |
| 4 | `rejected_count` | `18` |
| 5 | `loaded_count` | `228` |
| 6 | `accepted_count + rejected_count` | bằng `source_count` |
| 7 | `etl_logs` | 5 dòng `INFO`, không có dòng `ERROR` |
| 8 | `etl_quality_reports` | đúng 9 chỉ số |
| 9 | `overall_validity_rate` | `92.68` |
| 10 | `majors / students / payments` | `6 / 48 / 174` |
| 11 | Vi phạm khóa ngoại | `0 / 0` |
| 12 | Chạy lại lần 2 | số bản ghi nghiệp vụ không tăng |

Ngoài ra, trên giao diện Hop Web, workflow thành công khi:

- Các action trên canvas chuyển sang trạng thái hoàn tất (dấu check, không có viền đỏ).
- Log panel có dòng `Finished action [Success] (result=[true])`.
- Có dòng `Workflow execution finished` và không có `[Error]`.
- Action cuối `Finish run SUCCESS` chạy thành công.

## 2. Kiểm tra bằng SQL (nhanh nhất)

Chạy file `sql-verification.sql`:

```bash
docker exec -i etl-mysql mysql -uroot -p1234 \
  --default-character-set=utf8mb4 \
  < docs/evidence/sql-verification.sql
```

Hoặc mở file này trong DBeaver/MySQL Workbench rồi Execute All. Kết quả mẫu của lần chạy `run_id = 18` nằm trong `run-18-evidence.md`.

Kiểm tra nhanh chỉ trạng thái lần chạy mới nhất:

```bash
docker exec etl-mysql mysql -uroot -p1234 -e "
SELECT run_id, run_status, source_count, accepted_count,
       rejected_count, loaded_count
FROM etl_target.etl_runs
ORDER BY run_id DESC LIMIT 1;"
```

## 3. Chụp màn hình minh chứng

Nên chụp ít nhất **6 ảnh** và lưu vào `docs/evidence/screenshots/` theo thứ tự:

| Ảnh | Nội dung cần thấy |
|---|---|
| `01-hop-workflow-success.png` | Toàn bộ workflow `etl_apache_hop.hwf` trên Hop Web, các action đã chạy xong (màu xanh/check) |
| `02-hop-execution-log.png` | Log panel của Hop Web có `Finished action [Success]`, `Workflow execution finished`, không có `[Error]` |
| `03-run-summary.png` | Kết quả query bảng `etl_runs`: `run_status = SUCCESS`, `246 / 228 / 18 / 228` |
| `04-quality-report.png` | 9 dòng `etl_quality_reports`, đặc biệt `overall_validity_rate = 92.68` |
| `05-target-counts.png` | `majors = 6`, `students = 48`, `payments = 174`, FK violations = 0 |
| `06-rejected-records.png` | Bảng `etl_rejected_records` của lần chạy: 12 students + 6 payments |

Gợi ý chụp:

- **Windows:** `Win + Shift + S` rồi dán vào Paint/Word, hoặc dùng Snipping Tool.
- **macOS:** `Cmd + Shift + 4`.
- **Linux:** dùng GNOME Screenshot, Spectacle (KDE) hoặc Flameshot.
- Chụp cả **thanh địa chỉ/tiêu đề** hoặc **run_id** để chứng minh ảnh thuộc đúng lần chạy.
- Với SQL, chụp cả **câu query** phía trên và **bảng kết quả** phía dưới.

## 4. Chụp minh chứng nhánh lỗi (khuyến khích)

Bài lab có kiểm chứng xử lý lỗi. Có thể chụp thêm:

- `07-hop-failed-run.png`: workflow/action hiển thị lỗi.
- `08-run-failed-status.png`: `etl_runs` có `run_status = FAILED` (ví dụ `run_id = 10`).
- `09-error-log.png`: `etl_logs` có dòng `PIPELINE | ERROR | Workflow Apache Hop thất bại.`

## 5. Chạy lại và kiểm tra chống trùng

Chạy workflow lần nữa (từ Hop Web hoặc CLI), sau đó kiểm tra:

```bash
docker exec etl-mysql mysql -uroot -p1234 -e "
SELECT COUNT(*) AS majors FROM etl_target.majors;
SELECT COUNT(*) AS students FROM etl_target.students;
SELECT COUNT(*) AS payments FROM etl_target.payments;"
```

Kỳ vọng: vẫn `6 / 48 / 174`. Mỗi lần chạy chỉ thêm một dòng mới trong `etl_runs`, `etl_logs`, `etl_rejected_records`, `etl_quality_reports`.

## 6. Chạy workflow bằng CLI (nếu không dùng UI)

```bash
docker exec etl-hop-web sh -c \
  '/usr/local/tomcat/webapps/ROOT/hop-run.sh \
   -j=thhtlab2etl -e=local -r=local \
   -f=/hop/projects/thhtlab2etl/workflows/etl_apache_hop.hwf -l=MINIMAL'
```
