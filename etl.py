import configparser
import psycopg2
from sql_queries import copy_table_queries, insert_table_queries


def load_staging_tables(cur, conn):
    for query in copy_table_queries:
        cur.execute(query)
        conn.commit()


def insert_tables(cur, conn):
    for query in insert_table_queries:
        cur.execute(query)
        conn.commit()

def run_quality_checks(cur):
    """
    Run data quality checks on fact and dimension tables.
    """

    # 1️⃣ Row count check
    tables = ['immigration', 'city', 'airport', 'temperature', 'time']
    for table in tables:
        cur.execute(f"SELECT COUNT(*) FROM {table};")
        result = cur.fetchone()
        if result is None or result[0] == 0:
            raise ValueError(f"❌ Data quality check failed: {table} returned 0 rows.")
        print(f"✅ {table} passed row count check with {result[0]} records.")

    # 2️⃣ Null value check on primary keys
    pk_checks = {
        "immigration": "immigration_id",
        "city": "city",
        "airport": "airport_id",
        "temperature": "date",
        "time": "start_time"
    }

    for table, pk in pk_checks.items():
        cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {pk} IS NULL;")
        result = cur.fetchone()
        if result is None:
            raise ValueError(f"❌ Data quality check failed: could not fetch {table}.{pk}.")
        if result[0] > 0:
            raise ValueError(f"❌ Data quality check failed: {table}.{pk} contains NULL values.")
        print(f"✅ {table} passed NULL check on primary key {pk}.")


def main():
    config = configparser.ConfigParser()
    config.read('dwh.cfg')

    conn = psycopg2.connect("host={} dbname={} user={} password={} port={}".format(*config['CLUSTER'].values()))
    cur = conn.cursor()
    
    load_staging_tables(cur, conn)
    insert_tables(cur, conn)

    conn.close()


if __name__ == "__main__":
    main()