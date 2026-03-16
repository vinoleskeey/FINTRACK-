from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.transaction import Transaction
from models.user import User
from datetime import datetime
import csv
import io

export_bp = Blueprint("export", __name__)

# EXPORT TO CSV (Excel-compatible)
@export_bp.route("/csv", methods=["POST"])
@jwt_required()
def export_csv():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    transaction_type = data.get("type")  # income, expense, or all
    
    # Build query
    query = Transaction.query.filter_by(user_id=user_id)
    
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    if transaction_type and transaction_type != "all":
        query = query.filter_by(transaction_type=transaction_type)
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(["ID", "Date", "Description", "Category", "Type", "Amount", "Created At"])
    
    # Data
    for t in transactions:
        writer.writerow([
            t.id,
            t.date,
            t.description,
            t.category,
            t.transaction_type,
            t.amount,
            t.created_at
        ])
    
    output.seek(0)
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=transactions_{datetime.now().strftime('%Y%m%d')}.csv"
    response.headers["Content-type"] = "text/csv"
    
    return response

# EXPORT TO JSON
@export_bp.route("/json", methods=["POST"])
@jwt_required()
def export_json():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    transaction_type = data.get("type")
    
    query = Transaction.query.filter_by(user_id=user_id)
    
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    if transaction_type and transaction_type != "all":
        query = query.filter_by(transaction_type=transaction_type)
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    return jsonify({
        "export_date": datetime.now().isoformat(),
        "start_date": start_date,
        "end_date": end_date,
        "count": len(transactions),
        "transactions": [t.to_dict() for t in transactions]
    }), 200

# GENERATE BANK STATEMENT (Summary)
@export_bp.route("/statement", methods=["POST"])
@jwt_required()
def generate_statement():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    
    query = Transaction.query.filter_by(user_id=user_id)
    
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    
    transactions = query.order_by(Transaction.date.desc()).all()
    
    # Calculate totals
    total_income = sum(t.amount for t in transactions if t.transaction_type == "income")
    total_expense = sum(t.amount for t in transactions if t.transaction_type == "expense")
    balance = total_income - total_expense
    
    # Category breakdown
    income_by_category = {}
    expense_by_category = {}
    
    for t in transactions:
        if t.transaction_type == "income":
            income_by_category[t.category] = income_by_category.get(t.category, 0) + t.amount
        else:
            expense_by_category[t.category] = expense_by_category.get(t.category, 0) + t.amount
    
    return jsonify({
        "statement_period": {
            "start": start_date,
            "end": end_date
        },
        "summary": {
            "total_income": total_income,
            "total_expenses": total_expense,
            "net_balance": balance,
            "transaction_count": len(transactions)
        },
        "income_by_category": income_by_category,
        "expense_by_category": expense_by_category,
        "transactions": [t.to_dict() for t in transactions]
    }), 200

