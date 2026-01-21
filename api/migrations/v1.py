def up(cursor):
    cursor.execute("""
        CREATE TABLE scrape_results (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,

            job_id VARCHAR(100) NOT NULL,
            platform VARCHAR(50) NOT NULL,

            external_id VARCHAR(255),

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            data JSON NOT NULL,

            INDEX idx_job_id (job_id),
            INDEX idx_platform (platform),
            INDEX idx_created_at (created_at),

            UNIQUE KEY uniq_platform_external (platform, external_id)
        ) ENGINE=InnoDB;
    """)


def down(cursor):
    cursor.execute("""
        DROP TABLE IF EXISTS scrape_results;
    """)
