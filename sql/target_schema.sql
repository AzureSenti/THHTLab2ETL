CREATE TABLE IF NOT EXISTS majors (
    major_code VARCHAR(3) PRIMARY KEY,
    major_name VARCHAR(100) NOT NULL,
    faculty_code VARCHAR(10) NOT NULL,
    faculty_name VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS students (
    student_code VARCHAR(8) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    email VARCHAR(150),
    phone VARCHAR(30),
    major_code VARCHAR(3) NOT NULL,
    enrollment_year SMALLINT NOT NULL,
    student_status VARCHAR(20) NOT NULL,
    source_updated_at DATETIME,
    etl_updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_students_major FOREIGN KEY (major_code) REFERENCES majors(major_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS payments (
    payment_id VARCHAR(30) PRIMARY KEY,
    student_code VARCHAR(8) NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    payment_date DATETIME NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    payment_status VARCHAR(20) NOT NULL,
    semester VARCHAR(10) NOT NULL,
    academic_year VARCHAR(9) NOT NULL,
    source_updated_at DATETIME,
    etl_updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payments_student FOREIGN KEY (student_code) REFERENCES students(student_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS etl_runs (
    run_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    pipeline_name VARCHAR(100) NOT NULL,
    started_at DATETIME NOT NULL,
    finished_at DATETIME,
    run_status VARCHAR(20) NOT NULL,
    source_count INT DEFAULT 0,
    accepted_count INT DEFAULT 0,
    warning_count INT DEFAULT 0,
    rejected_count INT DEFAULT 0,
    loaded_count INT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS etl_logs (
    log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    run_id BIGINT,
    step_name VARCHAR(100),
    log_level VARCHAR(20),
    message TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_logs_run FOREIGN KEY (run_id) REFERENCES etl_runs(run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS etl_rejected_records (
    reject_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    run_id BIGINT,
    source_name VARCHAR(100) NOT NULL,
    source_key VARCHAR(100),
    record_data JSON NOT NULL,
    reject_reason TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_rejected_run FOREIGN KEY (run_id) REFERENCES etl_runs(run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS etl_quality_reports (
    report_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    run_id BIGINT NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(12,2),
    details JSON,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_quality_run FOREIGN KEY (run_id) REFERENCES etl_runs(run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
