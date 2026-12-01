import psycopg

with psycopg.connect(dbname="ask_your_data", user="north_app") as conn:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT category, SUM(quantity * unit_price) AS gross_sales
            FROM public.sales
            GROUP BY category
            ORDER BY gross_sales DESC
        """)
        for category, total in cur.fetchall():
            print(f"{category}: ₹{total:,.2f}")