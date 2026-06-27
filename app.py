# app.py
# REST API layer — mimics SAP OData service
# These endpoints work exactly like SAP Fiori consumes data

from flask import Flask, jsonify, request
from sqlalchemy import func
from models import RowStore, ColumnStore, get_session, init_db
from pipeline import run_pipeline
from benchmark import run_benchmark

app = Flask(__name__)

# Initialize database when app starts
init_db()

# ─────────────────────────────────────────
# ENDPOINT 1 — Health Check
# URL: GET /
# Like SAP system status check
# ─────────────────────────────────────────
@app.route("/")
def home():
    return jsonify({
        "status" : "running",
        "system" : "SAP HANA Data Pipeline Simulator",
        "version": "1.0",
        "endpoints": [
            "GET  /sales",
            "GET  /sales?city=Delhi",
            "GET  /sales/summary",
            "POST /sales",
            "GET  /benchmark"
        ]
    })


# ─────────────────────────────────────────
# ENDPOINT 2 — Get all sales
# URL: GET /sales
# URL: GET /sales?city=Delhi
# Like SAP OData: /sap/opu/odata/sales
# ─────────────────────────────────────────
@app.route("/sales", methods=["GET"])
def get_sales():
    session = get_session()

    # Check if city filter is passed
    city = request.args.get("city")

    query = session.query(RowStore)
    if city:
        query = query.filter(RowStore.city == city.title())

    records = query.limit(100).all()
    session.close()

    result = [{
        "id"      : r.id,
        "name"    : r.name,
        "city"    : r.city,
        "product" : r.product,
        "amount"  : r.amount,
        "category": r.category
    } for r in records]

    return jsonify({
        "status" : "success",
        "count"  : len(result),
        "filter" : f"city={city}" if city else "none",
        "data"   : result
    })


# ─────────────────────────────────────────
# ENDPOINT 3 — Sales summary
# URL: GET /sales/summary
# Shows total sales per city
# ─────────────────────────────────────────
@app.route("/sales/summary", methods=["GET"])
def get_summary():
    session = get_session()

    results = session.query(
        RowStore.city,
        func.count(RowStore.id).label("total_orders"),
        func.sum(RowStore.amount).label("total_amount"),
        func.avg(RowStore.amount).label("avg_amount")
    ).group_by(RowStore.city).all()

    session.close()

    summary = [{
        "city"         : r.city,
        "total_orders" : r.total_orders,
        "total_amount" : round(r.total_amount, 2),
        "avg_amount"   : round(r.avg_amount, 2)
    } for r in results]

    return jsonify({
        "status" : "success",
        "count"  : len(summary),
        "data"   : summary
    })


# ─────────────────────────────────────────
# ENDPOINT 4 — Add new sale record
# URL: POST /sales
# Body: JSON with name, city, product, amount
# ─────────────────────────────────────────
@app.route("/sales", methods=["POST"])
def add_sale():
    data = request.get_json()

    if not data:
        return jsonify({
            "status" : "error",
            "message": "No data provided"
        }), 400

    success, result = run_pipeline(data)

    if success:
        return jsonify({
            "status" : "success",
            "message": "Record saved successfully",
            "data"   : result
        }), 201
    else:
        return jsonify({
            "status" : "error",
            "message": "Validation failed",
            "errors" : result
        }), 400


# ─────────────────────────────────────────
# ENDPOINT 5 — Run benchmark
# URL: GET /benchmark
# Shows row store vs column store speed
# ─────────────────────────────────────────
@app.route("/benchmark", methods=["GET"])
def get_benchmark():
    results = run_benchmark()
    return jsonify({
        "status" : "success",
        "message": "Benchmark completed",
        "results": results
    })


# ─────────────────────────────────────────
# Start the Flask server
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n SAP HANA Simulator API is starting...")
    print(" Open browser and go to: http://localhost:5000")
    print(" Press Ctrl+C to stop\n")
    app.run(debug=True, port=5000)