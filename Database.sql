CREATE DATABASE AcademicPlatform
GO

USE AcademicPlatform
GO

CREATE TABLE Users(
    id INT IDENTITY PRIMARY KEY,
    fullname NVARCHAR(100),
    email NVARCHAR(100),
    username NVARCHAR(50),
    password NVARCHAR(100),
    otp_code NVARCHAR(10),
    is_verified BIT DEFAULT 0,
    role NVARCHAR(20) DEFAULT 'user',
    avatar VARCHAR(255)
)
CREATE TABLE Competitions(
    id INT IDENTITY PRIMARY KEY,
    title NVARCHAR(200),
    organization NVARCHAR(200),
    description NVARCHAR(500),
    deadline DATE,
    prize NVARCHAR(255),
    register_start DATE,
    register_end DATE
)

CREATE TABLE Submissions (
    id INT IDENTITY PRIMARY KEY,
    user_id INT,
    competition_id INT,
    file_path NVARCHAR(255),
    submitted_at DATETIME DEFAULT GETDATE(),

    FOREIGN KEY (user_id) REFERENCES Users(id),
    FOREIGN KEY (competition_id) REFERENCES Competitions(id),

    UNIQUE (user_id, competition_id)
)

CREATE TABLE Discussions(
    id INT IDENTITY PRIMARY KEY,
    user_id INT,
    content NVARCHAR(500),

    FOREIGN KEY (user_id) REFERENCES Users(id)
)

CREATE TABLE Likes (
    id INT IDENTITY PRIMARY KEY,
    user_id INT,
    discussion_id INT,

    FOREIGN KEY (user_id) REFERENCES Users(id),
    FOREIGN KEY (discussion_id) REFERENCES Discussions(id)
)

CREATE TABLE Comments (
    id INT IDENTITY PRIMARY KEY,
    discussion_id INT,
    user_id INT,
    content NVARCHAR(1000),
    created_at DATETIME DEFAULT GETDATE(),

    FOREIGN KEY (discussion_id) REFERENCES Discussions(id),
    FOREIGN KEY (user_id) REFERENCES Users(id)
)

CREATE TABLE competition_participants (
    id INT IDENTITY PRIMARY KEY,
    user_id INT,
    competition_id INT,
    join_date DATETIME DEFAULT GETDATE(),

    FOREIGN KEY (user_id) REFERENCES Users(id),
    FOREIGN KEY (competition_id) REFERENCES Competitions(id)
)
INSERT INTO Users
(fullname, email, username, password, otp_code, is_verified, role, avatar, otp_expire)
VALUES
(
'Administrator',
'admin@gmail.com',
'admin',
'123',
NULL,
1,
'admin',
NULL,
NULL
);
ALTER TABLE Discussions
ADD created_at DATETIME DEFAULT GETDATE();

UPDATE Users
SET role='admin'
WHERE username='admin'
SELECT username, role FROM Users
ALTER TABLE Users
SELECT TABLE_NAME 
FROM INFORMATION_SCHEMA.TABLES

select * from Users
DELETE FROM Users
WHERE id = 9;