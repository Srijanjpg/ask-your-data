import psycopg

with psycopg.connect(dbname="ask_your_data") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user")
        database, user = cur.fetchone()

print(f"Connected to {database} as {user}")