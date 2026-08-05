-- schema.sql
-- Defines all tables used by the Learning App.
-- Run once (via database/db.py init_db function) to create the database file.

-- Stores registered learners
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,       -- Never store plain text passwords
    role TEXT NOT NULL DEFAULT 'learner',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Stores lessons: text, video, or a combination
CREATE TABLE IF NOT EXISTS content (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    type TEXT NOT NULL,                -- 'text', 'video', or 'mixed'
    body_text TEXT,                    -- used when type is 'text' or 'mixed'
    video_url TEXT,                    -- used when type is 'video' or 'mixed'
    order_index INTEGER DEFAULT 0,     -- controls the order lessons are shown in
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Stores quiz questions linked to a piece of content
CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    correct_option TEXT NOT NULL,      -- one of 'a', 'b', 'c', 'd'
    FOREIGN KEY (content_id) REFERENCES content (id)
);

-- Stores each attempt a user makes at a quiz question
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    quiz_id INTEGER NOT NULL,
    selected_option TEXT NOT NULL,
    is_correct INTEGER NOT NULL,       -- SQLite has no boolean type, 0 = false, 1 = true
    attempted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
);

-- Stores every tracked user interaction (the "clickstream")
CREATE TABLE IF NOT EXISTS clickstream_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,                   -- nullable: event may happen before login
    session_id TEXT,                   -- groups events from the same browser session
    event_type TEXT NOT NULL,          -- 'login', 'logout', 'page_visit', 'button_click',
                                        -- 'video_play', 'video_pause', 'quiz_start',
                                        -- 'quiz_submit', 'quiz_score'
    element_id TEXT,                   -- which button/link/element triggered it
    page_url TEXT,                     -- which page the event happened on
    metadata TEXT,                     -- extra JSON-encoded details (e.g. video timestamp)
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
