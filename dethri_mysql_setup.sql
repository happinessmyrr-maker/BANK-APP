-- DeThri MySQL database setup
-- Run this once as a MySQL administrator:
-- mysql -u root -p < dethri_mysql_setup.sql
--
-- Replace the example password before production use and keep DB_PASSWORD
-- in .env set to the same value.

CREATE DATABASE IF NOT EXISTS `dethri`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'dethri_app'@'localhost'
  IDENTIFIED BY 'a-strong-password';

CREATE USER IF NOT EXISTS 'dethri_app'@'127.0.0.1'
  IDENTIFIED BY 'a-strong-password';

ALTER USER 'dethri_app'@'localhost'
  IDENTIFIED BY 'a-strong-password';

ALTER USER 'dethri_app'@'127.0.0.1'
  IDENTIFIED BY 'a-strong-password';

GRANT ALL PRIVILEGES ON `dethri`.* TO 'dethri_app'@'localhost';
GRANT ALL PRIVILEGES ON `dethri`.* TO 'dethri_app'@'127.0.0.1';

FLUSH PRIVILEGES;
