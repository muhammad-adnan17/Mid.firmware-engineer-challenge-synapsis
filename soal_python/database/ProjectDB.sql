-- MySQL dump for ProjectDB / nodeDB
CREATE DATABASE IF NOT EXISTS ProjectDB;
USE ProjectDB;

CREATE TABLE IF NOT EXISTS nodeDB (
  id VARCHAR(10) PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  updated_at DATETIME NOT NULL
);

-- seed optional
INSERT INTO nodeDB (id, name, updated_at) VALUES
('NODE-a7S12', 'Example Node', NOW())
ON DUPLICATE KEY UPDATE name=VALUES(name), updated_at=VALUES(updated_at);
