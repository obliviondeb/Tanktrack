from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_conn

full = input("Full name: ")
user = input("Username: ")
pw = getpass("Password (typing is hidden): ")
if len(pw) < 12:
    raise SystemExit("Password must be at least 12 characters.")

conn = get_conn()
cur = conn.cursor()
cur.execute(
    "INSERT INTO APP_USER (FullName, Username, PasswordHash) VALUES (%s, %s, %s)",
    (full, user, generate_password_hash(pw)))
conn.commit()
conn.close()
print("Created account:", user)