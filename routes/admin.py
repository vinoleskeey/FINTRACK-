from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.transaction import Transaction
from models.budget import Budget
from datetime import datetime
from sqlalchemy import func

admin_bp = Blueprint("admin", __name__)

def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != "admin":
            return jsonify({"error": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper

@admin_bp.route("/users", methods=["GET"])
@jwt_required()
@admin_required
def get_all_users():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "users": [u.to_dict() for u in users.items],
        "total": users.total,
        "page": page,
        "pages": users.pages
    }), 200

@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
@admin_required
def get_platform_stats():
    total_users = User.query.count()
    new_users_today = User.query.filter(User.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)).count()
    new_users_this_month = User.query.filter(User.created_at >= datetime.utcnow().replace(day=1, hour=0, minute=0, second=0)).count()
    total_transactions = Transaction.query.count()
    total_income = db.session.query(func.sum(Transaction.amount)).filter(Transaction.transaction_type == "income").scalar() or 0
    total_expenses = db.session.query(func.sum(Transaction.amount)).filter(Transaction.transaction_type == "expense").scalar() or 0
    total_budgets = Budget.query.count()
    over_budget_count = Budget.query.filter(Budget.spent_amount > Budget.limit_amount).count()
    return jsonify({
        "users": {"total": total_users, "new_today": new_users_today, "new_this_month": new_users_this_month},
        "transactions": {"total": total_transactions, "total_income": total_income, "total_expenses": total_expenses, "net_balance": total_income - total_expenses},
        "budgets": {"total": total_budgets, "over_budget": over_budget_count, "compliance_rate": ((total_budgets - over_budget_count) / total_budgets * 100) if total_budgets > 0 else 100},
        "generated_at": datetime.utcnow().isoformat()
    }), 200

@admin_bp.route("/user/<int:user_id>", methods=["GET"])
@jwt_required()
@admin_required
def get_user_analytics(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    transactions = Transaction.query.filter_by(user_id=user_id).all()
    total_income = sum(t.amount for t in transactions if t.transaction_type == "income")
    total_expenses = sum(t.amount for t in transactions if t.transaction_type == "expense")
    expense_categories = {}
    income_categories = {}
    for t in transactions:
        if t.transaction_type == "expense":
            expense_categories[t.category] = expense_categories.get(t.category, 0) + t.amount
        else:
            income_categories[t.category] = income_categories.get(t.category, 0) + t.amount
    budgets = Budget.query.filter_by(user_id=user_id).all()
    budget_performance = [{"category": b.category, "limit": b.limit_amount, "spent": b.spent_amount, "remaining": b.limit_amount - b.spent_amount, "status": "over" if b.spent_amount > b.limit_amount else "under", "percentage_used": (b.spent_amount / b.limit_amount * 100) if b.limit_amount > 0 else 0} for b in budgets]
    return jsonify({"user": user.to_dict(), "transactions": {"total": len(transactions), "total_income": total_income, "total_expenses": total_expenses, "net_balance": total_income - total_expenses}, "expense_categories": expense_categories, "income_categories": income_categories, "budget_performance": budget_performance}), 200

@admin_bp.route("/categories", methods=["GET"])
@jwt_required()
@admin_required
def get_category_stats():
    expense_categories = db.session.query(Transaction.category, func.count(Transaction.id).label("count"), func.sum(Transaction.amount).label("total")).filter(Transaction.transaction_type == "expense").group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc()).all()
    income_categories = db.session.query(Transaction.category, func.count(Transaction.id).label("count"), func.sum(Transaction.amount).label("total")).filter(Transaction.transaction_type == "income").group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc()).all()
    return jsonify({"expense_categories": [{"category": c[0], "count": c[1], "total": c[2]} for c in expense_categories], "income_categories": [{"category": c[0], "count": c[1], "total": c[2]} for c in income_categories]}), 200

@admin_bp.route("/user/<int:user_id>/role", methods=["PUT"])
@jwt_required()
@admin_required
def update_user_role(user_id):
    data = request.get_json()
    new_role = data.get("role")
    if new_role not in ["user", "admin"]:
        return jsonify({"error": "Invalid role"}), 400
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    user.role = new_role
    db.session.commit()
    return jsonify({"message": f"User role updated to {new_role}", "user": user.to_dict()}), 200

@admin_bp.route("/activity", methods=["GET"])
@jwt_required()
@admin_required
def get_recent_activity():
    recent_transactions = Transaction.query.order_by(Transaction.created_at.desc()).limit(20).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    return jsonify({"recent_transactions": [t.to_dict() for t in recent_transactions], "recent_users": [u.to_dict() for u in recent_users]}), 200

