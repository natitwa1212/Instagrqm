import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("instagram.db")

username = input("Enter account username: ").strip()

user = conn.execute(
    "SELECT id FROM users WHERE username = ?", (username,)
).fetchone()

if user:
    password = getpass("Enter new password: ")
    confirm = getpass("Confirm new password: ")

    if len(password) < 8:
        print("Password must be at least 8 characters.")
    elif password != confirm:
        print("Passwords do not match.")
    else:
        hashed = generate_password_hash(password)
        conn.execute(
            "UPDATE users SET password = ? WHERE id = ?",
            (hashed, user[0])
        )
        conn.commit()
        print("Password changed successfully!")
else:
    print("Username not found.")

conn.close()
