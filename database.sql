CREATE DATABASE career_prediction;

USE career_prediction;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100)
);

INSERT INTO users(email,password)
VALUES
('admin@gmail.com','1234');