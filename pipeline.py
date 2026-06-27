# pipeline.py
# This is our ABAP-inspired data pipeline
# It cleans, validates and loads data into column store

from models import RowStore, ColumnStore, get_session

# ─────────────────────────────────────────
# STEP 1 — VALIDATE
# Like ABAP function module — checks data
# before it enters the system
# ─────────────────────────────────────────
def validate_record(record):
    errors = []

    # Check name exists
    if not record.get("name") or record["name"].strip() == "":
        errors.append("Name is missing")

    # Check city exists
    if not record.get("city") or record["city"].strip() == "":
        errors.append("City is missing")

    # Check amount is valid
    if not record.get("amount"):
        errors.append("Amount is missing")
    elif float(record["amount"]) < 0:
        errors.append("Amount cannot be negative")

    # Check product exists
    if not record.get("product") or record["product"].strip() == "":
        errors.append("Product is missing")

    # Return result
    if errors:
        return False, errors
    return True, []


# ─────────────────────────────────────────
# STEP 2 — TRANSFORM
# Like ABAP internal table processing
# Cleans and formats the data
# ─────────────────────────────────────────
def transform_record(record):
    return {
        "name"    : record["name"].strip().title(),
        "city"    : record["city"].strip().title(),
        "product" : record["product"].strip().title(),
        "amount"  : round(float(record["amount"]), 2),
        "category": record.get("category", "General").strip().title()
    }


# ─────────────────────────────────────────
# STEP 3 — LOAD INTO ROW STORE
# Saves clean data into normal row table
# ─────────────────────────────────────────
def load_to_row_store(record, session):
    row = RowStore(
        name     = record["name"],
        city     = record["city"],
        product  = record["product"],
        amount   = record["amount"],
        category = record["category"]
    )
    session.add(row)
    session.flush()  # get the row id
    return row.id


# ─────────────────────────────────────────
# STEP 4 — LOAD INTO COLUMN STORE
# Saves same data column by column
# This is the SAP HANA style!
# ─────────────────────────────────────────
def load_to_column_store(record, row_id, session):
    for col_name, col_value in record.items():
        col = ColumnStore(
            row_id      = row_id,
            column_name = col_name,
            col_value   = str(col_value)
        )
        session.add(col)


# ─────────────────────────────────────────
# MAIN PIPELINE FUNCTION
# Runs all 4 steps for each record
# ─────────────────────────────────────────
def run_pipeline(record):
    session = get_session()

    try:
        # Step 1 — Validate
        is_valid, errors = validate_record(record)
        if not is_valid:
            print(f"✗ Rejected: {errors}")
            return False, errors

        # Step 2 — Transform
        clean_record = transform_record(record)

        # Step 3 — Load to row store
        row_id = load_to_row_store(clean_record, session)

        # Step 4 — Load to column store
        load_to_column_store(clean_record, row_id, session)

        # Save everything
        session.commit()
        print(f"✓ Record saved: {clean_record['name']} - {clean_record['amount']}")
        return True, clean_record

    except Exception as e:
        session.rollback()
        print(f"✗ Error: {str(e)}")
        return False, str(e)

    finally:
        session.close()


# ─────────────────────────────────────────
# TEST the pipeline with sample records
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n--- Testing Pipeline ---\n")

    # Good records - should pass
    test_records = [
        {"name": "john smith",  "city": "delhi",   "product": "laptop", "amount": 55000, "category": "electronics"},
        {"name": "sara khan",   "city": "mumbai",  "product": "phone",  "amount": 25000, "category": "electronics"},
        {"name": "ravi kumar",  "city": "chennai", "product": "chair",  "amount": 5000,  "category": "furniture"},
    ]

    # Bad records - should be rejected
    bad_records = [
        {"name": "",            "city": "delhi",   "product": "laptop", "amount": 55000},
        {"name": "test user",   "city": "",        "product": "phone",  "amount": -500},
    ]

    print("Testing good records:")
    for record in test_records:
        run_pipeline(record)

    print("\nTesting bad records (should be rejected):")
    for record in bad_records:
        run_pipeline(record)