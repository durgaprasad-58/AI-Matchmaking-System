-- MySQL 8.0.16+. Session time_zone is UTC.
CREATE TABLE IF NOT EXISTS users (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
 legacy_user_id VARCHAR(64) NULL,
 email VARCHAR(254) NULL,
 password_hash VARCHAR(255) NULL,
 is_active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 PRIMARY KEY (id), UNIQUE KEY uq_users_legacy_id (legacy_user_id),
 UNIQUE KEY uq_users_email (email), KEY idx_users_active (is_active),
 CONSTRAINT chk_users_email CHECK (email IS NULL OR CHAR_LENGTH(TRIM(email)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS profiles (
 user_id BIGINT UNSIGNED NOT NULL,
 display_name VARCHAR(120) NOT NULL,
 age TINYINT UNSIGNED NULL,
 profession VARCHAR(160) NULL,
 education VARCHAR(200) NULL,
 experience_years DECIMAL(5,2) NULL,
 location VARCHAR(160) NULL,
 professional_summary TEXT NULL,
 about_me TEXT NULL,
 mbti CHAR(4) NULL,
 online_preference ENUM('any','online','offline') NOT NULL DEFAULT 'any',
 visibility ENUM('public','connections','private') NOT NULL DEFAULT 'public',
 discovery_enabled BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 PRIMARY KEY (user_id), KEY idx_profiles_location (location),
 KEY idx_profiles_discovery (discovery_enabled, visibility),
 CONSTRAINT fk_profiles_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT chk_profiles_age CHECK (age IS NULL OR age BETWEEN 13 AND 120),
 CONSTRAINT chk_profiles_experience CHECK (experience_years IS NULL OR experience_years >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS skills (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, name VARCHAR(120) NOT NULL,
 normalized_name VARCHAR(120) NOT NULL, PRIMARY KEY (id),
 UNIQUE KEY uq_skills_name (normalized_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS user_skills (
 user_id BIGINT UNSIGNED NOT NULL, skill_id BIGINT UNSIGNED NOT NULL,
 proficiency ENUM('beginner','intermediate','advanced','expert','unspecified') NOT NULL DEFAULT 'unspecified',
 can_teach BOOLEAN NOT NULL DEFAULT FALSE, wants_to_learn BOOLEAN NOT NULL DEFAULT FALSE,
 PRIMARY KEY (user_id, skill_id), KEY idx_user_skills_skill (skill_id, user_id),
 CONSTRAINT fk_user_skills_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_user_skills_skill FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS interests (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, name VARCHAR(120) NOT NULL,
 normalized_name VARCHAR(120) NOT NULL, PRIMARY KEY (id),
 UNIQUE KEY uq_interests_name (normalized_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS user_interests (
 user_id BIGINT UNSIGNED NOT NULL, interest_id BIGINT UNSIGNED NOT NULL,
 PRIMARY KEY (user_id, interest_id), KEY idx_user_interests_interest (interest_id, user_id),
 CONSTRAINT fk_user_interests_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_user_interests_interest FOREIGN KEY (interest_id) REFERENCES interests(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS goals (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, name VARCHAR(160) NOT NULL,
 normalized_name VARCHAR(160) NOT NULL, PRIMARY KEY (id),
 UNIQUE KEY uq_goals_name (normalized_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS user_goals (
 user_id BIGINT UNSIGNED NOT NULL, goal_id BIGINT UNSIGNED NOT NULL,
 PRIMARY KEY (user_id, goal_id), KEY idx_user_goals_goal (goal_id, user_id),
 CONSTRAINT fk_user_goals_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_user_goals_goal FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS match_purposes (
 id SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT, code VARCHAR(64) NOT NULL,
 name VARCHAR(120) NOT NULL, PRIMARY KEY (id), UNIQUE KEY uq_match_purposes_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

INSERT IGNORE INTO match_purposes (code,name) VALUES
 ('study_partner','Study Partner'), ('project_partner','Project Partner'),
 ('professional_networking','Professional Networking'),
 ('career_interview_prep','Career and Interview Preparation'),
 ('mentorship','Mentorship'), ('hobby_activity','Hobby and Activity Partner'),
 ('social','General Social Connections');

CREATE TABLE IF NOT EXISTS user_purposes (
 user_id BIGINT UNSIGNED NOT NULL, purpose_id SMALLINT UNSIGNED NOT NULL,
 PRIMARY KEY (user_id, purpose_id), KEY idx_user_purposes_purpose (purpose_id, user_id),
 CONSTRAINT fk_user_purposes_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_user_purposes_purpose FOREIGN KEY (purpose_id) REFERENCES match_purposes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS user_preferences (
 user_id BIGINT UNSIGNED NOT NULL,
 online_preference ENUM('any','online','offline') NOT NULL DEFAULT 'any',
 max_distance_km DECIMAL(8,2) NULL, min_age TINYINT UNSIGNED NULL, max_age TINYINT UNSIGNED NULL,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 PRIMARY KEY (user_id),
 CONSTRAINT fk_user_preferences_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT chk_preferences_distance CHECK (max_distance_km IS NULL OR max_distance_km >= 0),
 CONSTRAINT chk_preferences_age CHECK (min_age IS NULL OR max_age IS NULL OR min_age <= max_age)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS availability (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, user_id BIGINT UNSIGNED NOT NULL,
 weekday TINYINT UNSIGNED NOT NULL, start_time TIME NOT NULL, end_time TIME NOT NULL,
 timezone VARCHAR(64) NOT NULL DEFAULT 'UTC', PRIMARY KEY (id),
 UNIQUE KEY uq_availability_slot (user_id, weekday, start_time, end_time, timezone),
 KEY idx_availability_search (weekday, start_time, end_time, timezone),
 CONSTRAINT fk_availability_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT chk_availability_weekday CHECK (weekday BETWEEN 0 AND 6),
 CONSTRAINT chk_availability_range CHECK (start_time < end_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS matches (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, requester_user_id BIGINT UNSIGNED NOT NULL,
 candidate_user_id BIGINT UNSIGNED NOT NULL, purpose_id SMALLINT UNSIGNED NOT NULL,
 score DECIMAL(5,2) NOT NULL, component_scores JSON NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (id),
 KEY idx_matches_requester_time (requester_user_id, created_at),
 KEY idx_matches_candidate (candidate_user_id, created_at), KEY idx_matches_purpose_score (purpose_id, score),
 CONSTRAINT fk_matches_requester FOREIGN KEY (requester_user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_matches_candidate FOREIGN KEY (candidate_user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_matches_purpose FOREIGN KEY (purpose_id) REFERENCES match_purposes(id),
 CONSTRAINT chk_matches_distinct CHECK (requester_user_id <> candidate_user_id),
 CONSTRAINT chk_matches_score CHECK (score BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS connections (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, user_low_id BIGINT UNSIGNED NOT NULL,
 user_high_id BIGINT UNSIGNED NOT NULL, requested_by BIGINT UNSIGNED NOT NULL,
 status ENUM('pending','accepted','rejected','cancelled','blocked') NOT NULL DEFAULT 'pending',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 PRIMARY KEY (id), UNIQUE KEY uq_connections_pair (user_low_id, user_high_id),
 KEY idx_connections_inbox (user_high_id, status, created_at),
 KEY idx_connections_outbox (requested_by, status, created_at),
 CONSTRAINT fk_connections_low FOREIGN KEY (user_low_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_connections_high FOREIGN KEY (user_high_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_connections_requester FOREIGN KEY (requested_by) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT chk_connections_order CHECK (user_low_id < user_high_id),
 CONSTRAINT chk_connections_requester CHECK (requested_by = user_low_id OR requested_by = user_high_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS feedback (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, user_id BIGINT UNSIGNED NOT NULL,
 matched_user_id BIGINT UNSIGNED NOT NULL,
 action ENUM('accepted','rejected','connected','not_interested') NOT NULL,
 rating TINYINT UNSIGNED NULL, comments TEXT NULL, legacy_source_key VARCHAR(100) NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (id),
 UNIQUE KEY uq_feedback_legacy_source (legacy_source_key),
 KEY idx_feedback_user_created (user_id, created_at),
 KEY idx_feedback_pair_action (user_id, matched_user_id, action),
 CONSTRAINT fk_feedback_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT fk_feedback_matched FOREIGN KEY (matched_user_id) REFERENCES users(id) ON DELETE CASCADE,
 CONSTRAINT chk_feedback_distinct CHECK (user_id <> matched_user_id),
 CONSTRAINT chk_feedback_rating CHECK (rating IS NULL OR rating BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
