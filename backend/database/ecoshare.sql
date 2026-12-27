-- CREATE DATABASE IF NOT EXISTS ecoshare;
-- USE ecoshare;

-- CREATE TABLE IF NOT EXISTS users (
--     user_id INT AUTO_INCREMENT PRIMARY KEY,
--     name VARCHAR(100) NOT NULL UNIQUE,
--     email VARCHAR(150) NOT NULL UNIQUE,
--     password VARCHAR(255) NOT NULL,
--     role ENUM('owner','renter') NOT NULL
-- );

-- CREATE TABLE IF NOT EXISTS items (
--     item_id INT AUTO_INCREMENT PRIMARY KEY,
--     owner_id INT NOT NULL,
--     item_name VARCHAR(100) NOT NULL,
--     category VARCHAR(100) NOT NULL,
--     description TEXT NOT NULL,
--     image VARCHAR(255) NOT NULL,
--     price_per_day DECIMAL(10,2) NOT NULL DEFAULT 1.00,
--     status VARCHAR(30) NOT NULL DEFAULT 'Available',
--     FOREIGN KEY (owner_id) REFERENCES users(user_id)
-- );

-- CREATE TABLE IF NOT EXISTS rentals (
--     rental_id INT AUTO_INCREMENT PRIMARY KEY,
--     item_id INT NOT NULL,
--     renter_id INT NOT NULL,
--     from_date DATE NOT NULL,
--     to_date DATE NOT NULL,
--     total_days int not null,
--     status VARCHAR(30) NOT NULL DEFAULT 'Pending',
--     FOREIGN KEY (item_id) REFERENCES items(item_id),
--     FOREIGN KEY (renter_id) REFERENCES users(user_id)
-- );

-- -- Demo accounts for classroom testing
-- INSERT IGNORE INTO users (name,email,password,role) VALUES
-- ('AbhayDamle','abhayd123@gmail.com','123','owner'),
-- ('AryaBhide','arya@gmail.com','1234','renter');

CREATE DATABASE IF NOT EXISTS ecoshare;
USE ecoshare;

-- USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('owner','renter') NOT NULL
);

-- ITEMS TABLE
CREATE TABLE IF NOT EXISTS items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    owner_id INT NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    image VARCHAR(255) NOT NULL,
    price_per_day DECIMAL(10,2) NOT NULL DEFAULT 1.00,
    status VARCHAR(30) NOT NULL DEFAULT 'Available',
    FOREIGN KEY (owner_id) REFERENCES users(user_id)
);

-- RENTALS TABLE
CREATE TABLE IF NOT EXISTS rentals (
    rental_id INT AUTO_INCREMENT PRIMARY KEY,
    item_id INT NOT NULL,
    renter_id INT NOT NULL,
    from_date DATE NOT NULL,
    to_date DATE NOT NULL,
    -- 
    USE ecoshare;

    ALTER TABLE rentals
    ADD COLUMN total_days INT NOT NULL DEFAULT 1,
    ADD COLUMN total_price DECIMAL(10,2) NOT NULL DEFAULT 0.00;

    FOREIGN KEY (item_id) REFERENCES items(item_id),
    FOREIGN KEY (renter_id) REFERENCES users(user_id)
);

-- DEMO ACCOUNTS
INSERT IGNORE INTO users (name,email,password,role) VALUES
('AbhayDamle','abhayd123@gmail.com','123','owner'),
('AryaBhide','arya@gmail.com','1234','renter');
