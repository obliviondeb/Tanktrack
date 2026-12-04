from dotenv import load_dotenv
from db import get_conn

load_dotenv(override=True)

conn = get_conn()
cur = conn.cursor()

cur.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
    ORDER BY table_name
""")

tables = cur.fetchall()

print("Tables found:")
for table in tables:
    print("-", table["table_name"])

if not tables:
    print("No tables found.")

cur.close()
conn.close()