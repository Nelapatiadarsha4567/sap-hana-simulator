# benchmark.py
# This file proves that column store is faster than row store
# We insert 100,000 records and compare query speeds

import time
from faker import Faker
from sqlalchemy import func, text
from models import RowStore, ColumnStore, get_session, engine, init_db

fake = Faker()

CITIES    = ["Delhi", "Mumbai", "Chennai", "Hyderabad", "Bangalore"]
PRODUCTS  = ["Laptop", "Phone", "Chair", "Desk", "Monitor"]
CATEGORIES = ["Electronics", "Furniture", "Accessories"]

# ─────────────────────────────────────────
# STEP 1 — Generate and insert fake data
# ─────────────────────────────────────────
def insert_fake_data(total_records=100000):
    print(f"\nInserting {total_records} fake records...")
    session = get_session()

    batch = []
    col_batch = []

    for i in range(1, total_records + 1):
        # Create fake record
        name     = fake.name()
        city     = fake.random_element(CITIES)
        product  = fake.random_element(PRODUCTS)
        amount   = round(fake.random_number(digits=5) / 10, 2)
        category = fake.random_element(CATEGORIES)

        # Add to row store batch
        batch.append(RowStore(
            name=name, city=city,
            product=product, amount=amount,
            category=category
        ))

        # Add to column store batch
        for col_name, col_value in {
            "name": name, "city": city,
            "product": product, "amount": str(amount),
            "category": category
        }.items():
            col_batch.append(ColumnStore(
                row_id=i,
                column_name=col_name,
                col_value=str(col_value)
            ))

        # Save every 1000 records
        if i % 1000 == 0:
            session.bulk_save_objects(batch)
            session.bulk_save_objects(col_batch)
            session.commit()
            batch = []
            col_batch = []
            print(f"  Inserted {i} records...", end="\r")

    session.close()
    print(f"\n✓ {total_records} records inserted successfully!")


# ─────────────────────────────────────────
# STEP 2 — Query Row Store
# Gets total amount — reads ALL columns
# ─────────────────────────────────────────
def query_row_store():
    session = get_session()
    start = time.time()

    total = session.query(
        func.sum(RowStore.amount)
    ).scalar()

    end = time.time()
    session.close()
    return round(end - start, 4), total


# ─────────────────────────────────────────
# STEP 3 — Query Column Store
# Gets total amount — reads ONLY amount column
# ─────────────────────────────────────────
def query_column_store():
    session = get_session()
    start = time.time()

    results = session.query(
        ColumnStore.col_value
    ).filter(
        ColumnStore.column_name == "amount"
    ).all()

    total = sum(float(r[0]) for r in results)

    end = time.time()
    session.close()
    return round(end - start, 4), total


# ─────────────────────────────────────────
# STEP 4 — Run benchmark and show results
# ─────────────────────────────────────────
def run_benchmark():
    print("\n--- Running Benchmark ---")
    print("Query: Total sales amount across all records\n")

    # Row store query
    print("Running Row Store query...")
    row_time, row_total = query_row_store()
    print(f"✓ Row Store done!")

    # Column store query
    print("Running Column Store query...")
    col_time, col_total = query_column_store()
    print(f"✓ Column Store done!")

    # Results
    print("\n" + "="*45)
    print("         BENCHMARK RESULTS")
    print("="*45)
    print(f"  Row Store time    : {row_time} seconds")
    print(f"  Column Store time : {col_time} seconds")
    print(f"  Total (Row)       : {row_total:,.2f}")
    print(f"  Total (Col)       : {col_total:,.2f}")
    print("="*45)

    if col_time < row_time:
        faster = round(row_time / col_time, 2)
        print(f"  Column Store is {faster}x faster than Row Store!")
    else:
        print(f"  Results vary by hardware!")
    print("="*45)

    return {
        "row_store_time"   : row_time,
        "column_store_time": col_time,
        "row_total"        : row_total,
        "col_total"        : col_total
    }


# ─────────────────────────────────────────
# Run everything
# ─────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    insert_fake_data(100000)
    run_benchmark()