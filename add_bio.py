import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

try:
    cursor.execute(
        "ALTER TABLE users ADD COLUMN bio TEXT"
    )
    conn.commit()
    print("Bio column added successfully!")

except Exception as e:
    print("Error:", e)

conn.close()