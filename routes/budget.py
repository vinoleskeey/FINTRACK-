from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.budget import Budget
from models.transaction import Transaction
from datetime import datetime

budget_bp = Blueprint("budget", __name__)

# AI Alert System
def check_budget_alerts(user_id, category, amount):
    """Check if adding this expense triggers a budget alert"""
    now = datetime.now()
    current_month = now.strftime("%Y-%m")
    
    # Get user's budget for this category and month
    budget = Budget.query.filter_by(
        user_id=user_id, 
        category=category, 
        month=current_month
    ).first()
    
    alerts = []
    
    if budget:
        new_spent = budget.spent_amount + amount
        percentage = (new_spent / budget.limit_amount) * 100
        
        # Generate AI-style alerts
        if percentage >= 100:
            alerts.append({
                "type": "critical",
                "message": f"⚠️ CRITICAL: You've exceeded your {category} budget by ₦{new_spent - budget.limit_amount:.2f}!",
                "category": category,
                "budget_limit": budget.limit_amount,
                "current_spent": new_spent,
                "action_required": "Stop spending in this category immediately."
            })
        elif percentage >= 90:
            alerts.append({
                "type": "warning",
                "message": f"🔴 ALERT: You've used {percentage:.1f}% of your {category} budget (₦{new_spent}/₦{budget.limit_amount})",
                "category": category,
                "budget_limit": budget.limit_amount,
                "current_spent": new_spent,
                "action_required": "Consider reducing spending in this category."
            })
        elif percentage >= 75:
            alerts.append({
                "type": "caution",
                "message": f"🟡 NOTICE: You've used {percentage:.1f}% of your {category} budget",
                "category": category,
                "budget_limit": budget.limit_amount,
                "current_spent": new_spent,
                "action_required": "Monitor your spending in this category."
            })
    
    return alerts

# CREATE/UPDATE BUDGET
@budget_bp.route("/", methods=["POST"])
@jwt_required()
def create_budget():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Frontend sends only monthly_limit, use default "General" category
    category = data.get("category", "General")
    limit_amount = data.get("monthly_limit") or data.get("limit_amount")
    month = data.get("month", datetime.now().strftime("%Y-%m"))
    
    if not limit_amount:
        return jsonify({"error": "Please provide monthly budget amount"}), 400
    
    # Check if budget already exists
    existing_budget = Budget.query.filter_by(
        user_id=user_id, 
        category=category, 
        month=month
    ).first()
    
    if existing_budget:
        existing_budget.limit_amount = limit_amount
        db.session.commit()
        return jsonify({"message": "Budget updated successfully", "budget": existing_budget.to_dict()}), 200
    else:
        new_budget = Budget(
            user_id=user_id,
            category=category,
            limit_amount=limit_amount,
            month=month
        )
        db.session.add(new_budget)
        db.session.commit()
        return jsonify({"message": "Budget created successfully", "budget": new_budget.to_dict()}), 201

# GET ALL BUDGETS
@budget_bp.route("/", methods=["GET"])
@jwt_required()
def get_budgets():
    user_id = get_jwt_identity()
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))
    
    budgets = Budget.query.filter_by(user_id=user_id, month=month).all()
    
    return jsonify({
        "budgets": [b.to_dict() for b in budgets],
        "month": month
    }), 200

# GET BUDGET ALERTS
@budget_bp.route("/alerts", methods=["GET"])
@jwt_required()
def get_alerts():
    user_id = get_jwt_identity()
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))
    
    budgets = Budget.query.filter_by(user_id=user_id, month=month).all()
    alerts = []
    
    for budget in budgets:
        percentage = (budget.spent_amount / budget.limit_amount * 100) if budget.limit_amount > 0 else 0
        
        if percentage >= 100:
            alerts.append({
                "type": "critical",
                "category": budget.category,
                "message": f"Over budget by ₦{budget.spent_amount - budget.limit_amount:.2f}",
                "severity": "high"
            })
        elif percentage >= 90:
            alerts.append({
                "type": "warning", 
                "category": budget.category,
                "message": f"Approaching limit ({percentage:.1f}% used)",
                "severity": "medium"
            })
    
    return jsonify({"alerts": alerts}), 200

# CHECK SPENDING WITH AI RECOMMENDATIONS
@budget_bp.route("/analyze", methods=["POST"])
@jwt_required()
def analyze_spending():
    user_id = get_jwt_identity()
    data = request.get_json()
    category = data.get("category")
    amount = data.get("amount")
    
    if not category or not amount:
        return jsonify({"error": "Please provide category and amount"}), 400
    
    # Get current spending
    now = datetime.now()
    current_month = now.strftime("%Y-%m")
    
    transactions = Transaction.query.filter_by(
        user_id=user_id,
        category=category,
        transaction_type="expense"
    ).filter(Transaction.date.like(f"{current_month}%")).all()
    
    total_spent = sum(t.amount for t in transactions)
    
    # Get budget
    budget = Budget.query.filter_by(
        user_id=user_id,
        category=category,
        month=current_month
    ).first()
    
    # AI Analysis
    analysis = {
        "category": category,
        "current_spending": total_spent,
        "requested_amount": amount,
        "projected_total": total_spent + amount,
        "budget_limit": budget.limit_amount if budget else None,
        "recommendations": []
    }
    
    if budget:
        projected = total_spent + amount
        if projected > budget.limit_amount:
            analysis["recommendations"].append({
                "type": "warning",
                "message": f"This purchase will exceed your {category} budget by ₦{projected - budget.limit_amount:.2f}"
            })
            analysis["recommendations"].append({
                "type": "suggestion",
                "message": f"Consider reducing your {category} spending by at least ₦{projected - budget.limit_amount:.2f} to stay within budget."
            })
        
        remaining = budget.limit_amount - projected
        if remaining > 0 and remaining < budget.limit_amount * 0.25:
            analysis["recommendations"].append({
                "type": "caution",
                "message": f"Only ₦{remaining:.2f} remaining in your {category} budget for this month."
            })
    
    return jsonify(analysis), 200

# DELETE BUDGET
@budget_bp.route("/<int:budget_id>", methods=["DELETE"])
@jwt_required()
def delete_budget(budget_id):
    user_id = get_jwt_identity()
    
    budget = Budget.query.filter_by(id=budget_id, user_id=user_id).first()
    
    if not budget:
        return jsonify({"error": "Budget not found"}), 404
    
    db.session.delete(budget)
    db.session.commit()
    
    return jsonify({"message": "Budget deleted successfully"}), 200
