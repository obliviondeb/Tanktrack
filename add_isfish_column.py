
from db import get_conn

conn = get_conn()

try:
    cur = conn.cursor()

    # Add the missing column if it does not exist
    cur.execute("""
        ALTER TABLE public.category
        ADD COLUMN IF NOT EXISTS isfish BOOLEAN
        NOT NULL DEFAULT FALSE;
    """)

    # Add default categories without duplicating existing ones
    cur.execute("""
        INSERT INTO public.category (categoryname, isfish)
        VALUES
            ('Freshwater Fish', TRUE),
            ('Saltwater Fish', TRUE),
            ('Fish Food', FALSE),
            ('Aquarium Accessories', FALSE),
            ('Aquarium Equipment', FALSE),
            ('Fish Medicine', FALSE)
        ON CONFLICT (categoryname) DO NOTHING;
    """)

    conn.commit()
    print("SUCCESS: Column and default categories are ready.")

finally:
    conn.close()

    conn.close()