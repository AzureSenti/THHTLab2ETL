CREATE TABLE IF NOT EXISTS majors (
    major_code VARCHAR(3) PRIMARY KEY,
    major_name VARCHAR(100) NOT NULL,
    faculty_code VARCHAR(10) NOT NULL,
    faculty_name VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS source_students (
    source_row_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50),
    full_name VARCHAR(100),
    date_of_birth VARCHAR(20),
    email VARCHAR(150),
    phone VARCHAR(30),
    major_code VARCHAR(10),
    enrollment_year VARCHAR(10),
    student_status VARCHAR(30),
    updated_at VARCHAR(30)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS source_payments (
    payment_id VARCHAR(30) PRIMARY KEY,
    student_code VARCHAR(8),
    amount DECIMAL(12,2),
    payment_date DATETIME,
    payment_method VARCHAR(30),
    payment_status VARCHAR(20),
    semester VARCHAR(10),
    academic_year VARCHAR(9),
    updated_at DATETIME
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
