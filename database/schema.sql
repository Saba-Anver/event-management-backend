-- 1. Create and select the Database
CREATE DATABASE EventRSVPDB;
GO


--2. Create table Users
CREATE TABLE users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT GETDATE()
);

-- 3. Create Events Table
CREATE TABLE events (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    date_time DATETIME NOT NULL,
    location VARCHAR(255) NOT NULL,
    created_by INT NOT NULL,
    created_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_events_users FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
);

-- 4. Create RSVPs Table (Default updated to NOT_GOING)
CREATE TABLE rsvps (
    id INT IDENTITY(1,1) PRIMARY KEY,
    event_id INT NOT NULL,
    user_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'NOT_GOING' CHECK (status IN ('GOING', 'NOT_GOING', 'MAYBE')),
    updated_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_rsvps_events FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    CONSTRAINT FK_rsvps_users FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE NO ACTION,
    CONSTRAINT UQ_event_user UNIQUE (event_id, user_id)
);

