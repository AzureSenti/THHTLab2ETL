-- =====================================================================
-- THHTLab2ETL - Kiểm chứng kết quả Apache Hop
-- Chạy trong MySQL (container etl-mysql):
--   docker exec -i etl-mysql mysql -uroot -p1234 \
--     --default-character-set=utf8mb4 < docs/evidence/sql-verification.sql
-- =====================================================================

-- Lấy lần chạy gần nhất. Đổi thành một số cụ thể nếu muốn xem run khác,
-- ví dụ: SET @run_id := 18;
SET @run_id := (SELECT MAX(run_id) FROM etl_target.etl_runs);

SELECT '=== 1. RUN SUMMARY ===' AS section;
SELECT run_id, pipeline_name, run_status,
       source_count, accepted_count, warning_count,
       rejected_count, loaded_count, started_at, finished_at
FROM etl_target.etl_runs
WHERE run_id = @run_id;

SELECT '=== 2. LOGS ===' AS section;
SELECT log_id, step_name, log_level, message
FROM etl_target.etl_logs
WHERE run_id = @run_id
ORDER BY log_id;

SELECT '=== 3. QUALITY REPORT ===' AS section;
SELECT report_id, metric_name, metric_value, details
FROM etl_target.etl_quality_reports
WHERE run_id = @run_id
ORDER BY report_id;

SELECT '=== 4. REJECTED RECORDS BY SOURCE ===' AS section;
SELECT source_name, COUNT(*) AS rejected_records
FROM etl_target.etl_rejected_records
WHERE run_id = @run_id
GROUP BY source_name
ORDER BY source_name;

SELECT '=== 5. TARGET COUNTS ===' AS section;
SELECT 'majors' AS dataset, COUNT(*) AS total FROM etl_target.majors
UNION ALL
SELECT 'students', COUNT(*) FROM etl_target.students
UNION ALL
SELECT 'payments', COUNT(*) FROM etl_target.payments;

SELECT '=== 6. FOREIGN KEY CHECKS ===' AS section;
SELECT 'students_without_major' AS check_name, COUNT(*) AS violations
FROM etl_target.students s
LEFT JOIN etl_target.majors m ON s.major_code = m.major_code
WHERE m.major_code IS NULL
UNION ALL
SELECT 'payments_without_student', COUNT(*)
FROM etl_target.payments p
LEFT JOIN etl_target.students s ON p.student_code = s.student_code
WHERE s.student_code IS NULL;

-- =====================================================================
-- Kỳ vọng (với bộ dữ liệu hiện tại):
--   run_status       = SUCCESS
--   source_count     = 246
--   accepted_count   = 228
--   rejected_count   = 18
--   loaded_count     = 228
--   majors           = 6
--   students         = 48
--   payments         = 174
--   FK violations    = 0
--   quality metrics  = 9 dòng
--   validity rate    = 92.68
-- =====================================================================
