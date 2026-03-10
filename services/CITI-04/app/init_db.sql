-- Create MySQL user and grant privileges
CREATE USER 'web_db_user'@'localhost' IDENTIFIED BY 'P@ssw0rd123!';
GRANT ALL PRIVILEGES ON app_db.* TO 'web_db_user'@'localhost';
FLUSH PRIVILEGES;

CREATE DATABASE IF NOT EXISTS app_db;

USE app_db;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password CHAR(32) NOT NULL
);

-- Seed curator profile
INSERT INTO users (username, password)
VALUES ('seoyeon', MD5(CONCAT(MD5('ThisIsNotPartOfTheChallenge!'), MD5('seoyeon'))));
