from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.transaction import Transaction
from models.budget import Budget
from datetime import datetime
from ai.categorizer import predict_category

transactions_bp = Blueprint("transactions", __name__)

# CREATE TRANSACTION
@transactions_bp.route("/", methods=["POST"])
@jwt_required()
def create_transaction():
    user_id = get_jwt_identity()
    data = request.get_json()
    description = data.get("description")
    amount = data.get("amount")
    transaction_type = data.get("transaction_type")
    date = data.get("date")

    # Use today's date if not provided
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")

    if not description or not amount or not transaction_type:
        return jsonify({"error": "Please provide description, amount, and transaction_type"}), 400

    if date:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400
    
    created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S.%f")
    category = predict_category(description)

    transaction = Transaction(
        user_id=user_id,
        description=description,
        amount=amount,
        transaction_type=transaction_type,
        category=category,
        date=date,
        created_at=created_at
    )

    # Update budget spent amount if this is an expense
    if transaction_type == "expense":
        month = date[:7] if date else datetime.now().strftime("%Y-%m")
        budget = Budget.query.filter_by(user_id=user_id, category=category, month=month).first()
        if budget:
            budget.spent_amount += amount
            db.session.add(budget)

    db.session.add(transaction)
    db.session.commit()
    return jsonify({
        "message": "Transaction created successfully",
        "predicted_category": category
    }), 201

# GET ALL TRANSACTIONS FOR USER
@transactions_bp.route("/", methods=["GET"])
@jwt_required()
def get_transactions():
    user_id = get_jwt_identity()
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    output = []
    for t in transactions:
        output.append({
            "id": t.id,
            "description": t.description,
            "amount": t.amount,
            "category": t.category,
            "transaction_type": t.transaction_type,
            "date": t.date,
            "created_at": t.created_at
        })
    return jsonify(output), 200

# GET SINGLE TRANSACTION
@transactions_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_transaction(id):
    user_id = get_jwt_identity()
    transaction = Transaction.query.filter_by(id=id, user_id=user_id).first()
    if not transaction:
        return jsonify({"error": "Transaction not found"}), 404
    return jsonify({
        "id": transaction.id,
        "description": transaction.description,
        "amount": transaction.amount,
        "category": transaction.category,
        "transaction_type": transaction.transaction_type,
        "date": transaction.date,
        "created_at": transaction.created_at
    }), 200

# UPDATE TRANSACTION
@transactions_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
def update_transaction(id):
    user_id = get_jwt_identity()
    transaction = Transaction.query.filter_by(id=id, user_id=user_id).first()
    if not transaction:
        return jsonify({"error": "Transaction not found"}), 404

    data = request.get_json()
    old_amount = transaction.amount
    old_category = transaction.category
    old_type = transaction.transaction_type
    
    transaction.description = data.get("description", transaction.description)
    transaction.amount = data.get("amount", transaction.amount)
    transaction.category = data.get("category", transaction.category)
    transaction.transaction_type = data.get("transaction_type", transaction.transaction_type)
    transaction.date = data.get("date", transaction.date)

    # Update budget if expense changed
    if old_type == "expense" or transaction.transaction_type == "expense":
        month = transaction.date[:7] if transaction.date else datetime.now().strftime("%Y-%m")
        
        # Reverse old budget impact
        if old_type == "expense":
            old_budget = Budget.query.filter_by(user_id=user_id, category=old_category, month=month).first()
            if old_budget:
                old_budget.spent_amount = max(0, old_budget.spent_amount - old_amount)
        
        # Apply new budget impact
        if transaction.transaction_type == "expense":
            new_budget = Budget.query.filter_by(user_id=user_id, category=transaction.category, month=month).first()
            if new_budget:
                new_budget.spent_amount += transaction.amount

    db.session.commit()
    return jsonify({"message": "Transaction updated successfully"}), 200

# DELETE TRANSACTION
@transactions_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_transaction(id):
    user_id = get_jwt_identity()
    transaction = Transaction.query.filter_by(id=id, user_id=user_id).first()
    if not transaction:
        return jsonify({"error": "Transaction not found"}), 404

    # Reverse budget impact if it was an expense
    if transaction.transaction_type == "expense":
        month = transaction.date[:7] if transaction.date else datetime.now().strftime("%Y-%m")
        budget = Budget.query.filter_by(user_id=user_id, category=transaction.category, month=month).first()
        if budget:
            budget.spent_amount = max(0, budget.spent_amount - transaction.amount)

    db.session.delete(transaction)
    db.session.commit()
    return jsonify({"message": "Transaction deleted successfully"}), 200
