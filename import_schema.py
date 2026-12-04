from pathlib import Path
from dotenv import load_dotenv
from db import get_conn

load_dotenv(override=True)

sql = Path("schema_render.sql").read_text(encoding="utf-8")

conn = get_conn()

try:
    with conn:
        with conn.cursor() as cur:
            cur.execute(sql)

    print("Schema imported successfully!")

except Exception as e:
    print("Import failed:", e)

finally:
    conn.close()