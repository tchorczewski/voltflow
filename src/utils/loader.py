from typing import Any, List

from psycopg2.extras import execute_values


def write_to_db(conn: Any, df: Any) -> None:
    '''Write one dataframe to the database.'''
    rows = df.select("time_utc", "time_dk", 'price_area', 'day_ahead_price_dkk', 'day_ahead_price_eur').collect()
    records = [(r.time_utc, r.time_dk, r.price_area, r.day_ahead_price_dkk, r.day_ahead_price_eur) for r in rows]

    query = """
    INSERT INTO dayaheadprices (time_utc, time_dk, price_area, day_ahead_price_dkk, day_ahead_price_eur) values %s
    ON CONFLICT (time_utc, price_area) DO NOTHING
    """
    try:
        with conn.cursor() as cursor:
            execute_values(cursor, query, records)
        conn.commit()
    except Exception as e:
        print(f'Something went wrong {e}')
        conn.rollback()


def write_to_db_multiple(conn: Any, dfs: List[Any]) -> None:
    '''Write a list of dataframes to the database.'''
    for df in dfs:
        write_to_db(conn, df)