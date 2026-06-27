# models.py
# This file creates our two tables:
# 1. Row Store  - normal way of storing data
# 2. Column Store - SAP HANA style of storing data

from sqlalchemy import create_engine, Column, Integer, String, Float, text
from sqlalchemy.orm import declarative_base, sessionmaker
from config import get_config

# Get database settings
config = get_config()

# Create database engine
engine = create_engine(config["db_url"], echo=False)

# Base class for all tables
Base = declarative_base()

# ─────────────────────────────────────────
# TABLE 1 — Row Store (normal database)
# Stores complete rows like normal MySQL
# Example: [John, 25, Delhi, 5000]
# ─────────────────────────────────────────
class RowStore(Base):
    __tablename__ = "row_store"

    id       = Column(Integer, primary_key=True)
    name     = Column(String)
    city     = Column(String)
    product  = Column(String)
    amount   = Column(Float)
    category = Column(String)

    def __repr__(self):
        return f"Row({self.name}, {self.city}, {self.amount})"


# ─────────────────────────────────────────
# TABLE 2 — Column Store (SAP HANA style)
# Stores each value with its column name
# Example: [row_id=1, col_name="amount", col_value=5000]
# To get all amounts → filter where col_name = "amount"
# ─────────────────────────────────────────
class ColumnStore(Base):
    __tablename__ = "column_store"

    id          = Column(Integer, primary_key=True)
    row_id      = Column(Integer)   # which row this belongs to
    column_name = Column(String)    # name of the column
    col_value   = Column(String)    # value stored as string

    def __repr__(self):
        return f"Col(row={self.row_id}, {self.column_name}={self.col_value})"


# ─────────────────────────────────────────
# Create all tables in the database
# ─────────────────────────────────────────
def init_db():
    Base.metadata.create_all(engine)
    print("✓ Database tables created successfully!")

# ─────────────────────────────────────────
# Create a session to talk to the database
# ─────────────────────────────────────────
def get_session():
    Session = sessionmaker(bind=engine)
    return Session()


# Run this file directly to test
if __name__ == "__main__":
    init_db()
    print("✓ Row Store table ready!")
    print("✓ Column Store table ready!")
    print("✓ models.py is working correctly!")