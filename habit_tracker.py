
import sqlite3
from datetime import date

DB_NAME = "habits.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def setup_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS completions (
                habit_id INTEGER,
                completed_on TEXT,
                FOREIGN KEY(habit_id) REFERENCES habits(id),
                PRIMARY KEY(habit_id, completed_on)
            )
        """)


def add_habit():
    name = input("Enter habit name: ").strip()

    if not name:
        print("Habit name cannot be empty!")
        return

    try:
        with connect_db() as conn:
            conn.execute(
                "INSERT INTO habits (name) VALUES (?)",
                (name,)
            )
        print("Habit added successfully!")

    except sqlite3.IntegrityError:
        print("This habit already exists!")


def show_habits():
    with connect_db() as conn:
        habits = conn.execute(
            "SELECT id, name FROM habits ORDER BY id"
        ).fetchall()

    if not habits:
        print("No habits found!")
        return

    print("\nYour Habits")
    print("-" * 35)

    for habit_id, name in habits:
        print(f"{habit_id}. {name}")


def complete_habit():
    show_habits()

    try:
        habit_id = int(input("\nEnter habit ID: "))
    except ValueError:
        print("Enter a valid number!")
        return

    today = date.today().isoformat()

    with connect_db() as conn:
        habit = conn.execute(
            "SELECT name FROM habits WHERE id = ?",
            (habit_id,)
        ).fetchone()

        if not habit:
            print("Habit not found!")
            return

        try:
            conn.execute(
                """INSERT INTO completions
                   (habit_id, completed_on)
                   VALUES (?, ?)""",
                (habit_id, today)
            )
            print(f"{habit[0]} marked completed!")

        except sqlite3.IntegrityError:
            print("Already completed today!")


def show_report():
    today = date.today().isoformat()

    with connect_db() as conn:
        habits = conn.execute("""
            SELECT h.id, h.name,
            COUNT(c.completed_on)
            FROM habits h
            LEFT JOIN completions c
            ON h.id = c.habit_id
            GROUP BY h.id, h.name
        """).fetchall()

        completed = conn.execute("""
            SELECT COUNT(*)
            FROM completions
            WHERE completed_on = ?
        """, (today,)).fetchone()[0]

    print("\n===== HABIT REPORT =====")

    for habit_id, name, total in habits:
        print(f"{name}: {total} total completions")

    print(f"\nCompleted today: {completed}/{len(habits)}")


def main():
    setup_database()

    while True:
        print("\n===== HABIT TRACKER =====")
        print("1. Add Habit")
        print("2. View Habits")
        print("3. Complete Habit")
        print("4. View Report")
        print("5. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_habit()
        elif choice == "2":
            show_habits()
        elif choice == "3":
            complete_habit()
        elif choice == "4":
            show_report()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()
