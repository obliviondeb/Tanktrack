from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_conn

user = input("Username to update: ")
pw = getpass("New password (min 12 characters): ")
if len(pw) < 12:
    raise SystemExit("Password too short.")

conn = get_conn()
cur = conn.cursor()
cur.execute("UPDATE APP_USER SET PasswordHash = %s WHERE Username = %s",
            (generate_password_hash(pw), user))
print("Updated." if cur.rowcount else "No such user.")
conn.commit()
conn.close()
