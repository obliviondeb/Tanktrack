
from getpass import getpass
from dotenv import load_dotenv
from werkzeug.security import check_password_hash
from db import get_conn

load_dotenv(override=True)

username = input("Enter your username: ").strip()
password = getpass("Enter your password: ")

conn = get_conn()
cur = conn.cursor()

cur.execute(
    "SELECT * FROM APP_USER WHERE Username = %s",
    (username,)
)

user = cur.fetchone()

print("\nUsername found:", bool(user))

if user:
    print(
        "Password matches:",
        check_password_hash(user["PasswordHash"], password)
    )

cur.close()
conn.close()
