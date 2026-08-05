# seed_data.py
# One-time script to populate the database with sample lessons and quiz questions,
# so you have content to test the app with right away.
# Run with: python seed_data.py

# seed_data.py
# One-time script to populate the database with sample lessons and quiz questions,
# so you have content to test the app with right away.
# Run with: python seed_data.py
#
# Safe to run more than once: if lessons already exist, it skips re-inserting
# them instead of creating duplicates.

from database.db import get_db_connection, init_db

def seed():
    init_db()  # make sure tables exist first
    conn = get_db_connection()

    # Guard against duplicate data if this script is run more than once.
    existing_count = conn.execute("SELECT COUNT(*) AS n FROM content").fetchone()["n"]
    if existing_count > 0:
        print(f"Database already has {existing_count} lesson(s) - skipping seed to avoid duplicates.")
        print("(Delete database/learning_app.db and re-run this script if you want a clean slate.)")
        conn.close()
        return

    # Lesson 1: text-only
    c1 = conn.execute(
        "INSERT INTO content (title, type, body_text, order_index) VALUES (?, ?, ?, ?)",
        ("Introduction to Python", "text",
         "Python is a beginner-friendly programming language known for its readable syntax.",
         1),
    )
    content_id_1 = c1.lastrowid

    # Lesson 2: video-only
    c2 = conn.execute(
        "INSERT INTO content (title, type, video_url, order_index) VALUES (?, ?, ?, ?)",
        ("Variables and Data Types", "video",
         "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
         2),
    )
    content_id_2 = c2.lastrowid

    # Lesson 3: "mixed" - text AND video together, to demonstrate the
    # assignment's "combination of content types" requirement.
    c3 = conn.execute(
        "INSERT INTO content (title, type, body_text, video_url, order_index) VALUES (?, ?, ?, ?, ?)",
        ("Functions in Python", "mixed",
         "A function is a reusable block of code. Watch the short clip below, "
         "then try writing your own function.",
         "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
         3),
    )
    content_id_3 = c3.lastrowid

    # Quiz question for lesson 1
    conn.execute(
        """INSERT INTO quizzes
           (content_id, question, option_a, option_b, option_c, option_d, correct_option)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (content_id_1,
         "Which of these is a valid Python variable name?",
         "2value", "my_value", "my-value", "class",
         "b"),
    )

    # Quiz question for lesson 2
    conn.execute(
        """INSERT INTO quizzes
           (content_id, question, option_a, option_b, option_c, option_d, correct_option)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (content_id_2,
         "Which data type would you use to store True/False?",
         "int", "str", "bool", "float",
         "c"),
    )

    # Quiz question for lesson 3
    conn.execute(
        """INSERT INTO quizzes
           (content_id, question, option_a, option_b, option_c, option_d, correct_option)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (content_id_3,
         "What keyword defines a function in Python?",
         "func", "def", "function", "lambda",
         "b"),
    )

    conn.commit()
    conn.close()
    print("Sample data inserted successfully: 3 lessons (text, video, mixed) with 1 quiz question each.")


if __name__ == "__main__":
    seed()
