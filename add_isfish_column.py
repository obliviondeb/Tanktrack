from db import get_conn

conn = get_conn()

try:
    cur = conn.cursor()

    cur.execute("""
        ALTER TABLE public.category
        ADD COLUMN IF NOT EXISTS isfish BOOLEAN
        NOT NULL DEFAULT FALSE;
    """)

    conn.commit()
    print("SUCCESS: isfish column is ready.")

finally:
    conn.close()