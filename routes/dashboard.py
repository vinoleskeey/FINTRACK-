from flask import Blueprint, jsonify
from extensions import db
from models.transaction import Transaction
from models.budget import Budget
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from datetime import datetime, timedelta
import pickle
import os

dashboard_bp = Blueprint("dashboard", __name__)

# Load AI model for category prediction
def load_ai_model():
    """Load the trained AI model for category prediction"""
    try:
        model_path = 'ML/model.pkl'
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                return pickle.load(f)
    except Exception as e:
        print(f"Error loading AI model: {e}")
    return None

def predict_category_ai(description):
    """Predict category using AI model"""
    try:
        model_data = load_ai_model()
        if model_data:
            model = model_data['model']
            vectorizer = model_data['vectorizer']
            X = vectorizer.transform([description.lower()])
            category = model.predict(X)[0]
            probabilities = model.predict_proba(X)[0]
            confidence = max(probabilities) * 100
            return {'category': category, 'confidence': round(confidence, 2)}
    except Exception as e:
        print(f"Error predicting category: {e}")
    return {'category': 'Other', 'confidence': 0}

# GET DASHBOARD STATISTICS - Frontend Ready JSON
@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():
    current_user_id = get_jwt_identity()
    
    # Get total income
    total_income = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user_id,
        Transaction.transaction_type == "income"
    ).scalar() or 0
    
    # Get total expenses
    total_expenses = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user_id,
        Transaction.transaction_type == "expense"
    ).scalar() or 0
    
    # Get balance
    balance = total_income - total_expenses
    
    # Get recent transactions
    recent_transactions = Transaction.query.filter_by(
        user_id=current_user_id
    ).order_by(Transaction.date.desc()).limit(10).all()
    
    # Get expenses by category with percentages
    expenses_by_category = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount)
    ).filter(
        Transaction.user_id == current_user_id,
        Transaction.transaction_type == "expense"
    ).group_by(Transaction.category).all()
    
    # Format for pie chart
    category_labels = []
    category_values = []
    category_percentages = []
    
    for category, amount in expenses_by_category:
        category_labels.append(category)
        category_values.append(float(amount))
        if total_expenses > 0:
            percentage = (float(amount) / total_expenses) * 100
            category_percentages.append(round(percentage, 1))
        else:
            category_percentages.append(0)
    
    # Get income by category
    income_by_category = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount)
    ).filter(
        Transaction.user_id == current_user_id,
        Transaction.transaction_type == "income"
    ).group_by(Transaction.category).all()
    
    income_labels = [cat for cat, _ in income_by_category]
    income_values = [float(amt) for _, amt in income_by_category]
    
    # Get monthly trends (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_date = datetime.now() - timedelta(days=30 * i)
        month_str = month_date.strftime("%Y-%m")
        month_label = month_date.strftime("%b")
        
        month_income = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user_id,
            Transaction.transaction_type == "income",
            Transaction.date.like(f"{month_str}%")
        ).scalar() or 0
        
        month_expense = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user_id,
            Transaction.transaction_type == "expense",
            Transaction.date.like(f"{month_str}%")
        ).scalar() or 0
        
        monthly_data.append({
            "month": month_label,
            "income": float(month_income),
            "expense": float(month_expense)
        })
    
    # Get daily spending (last 7 days)
    daily_data = []
    for i in range(6, -1, -1):
        day_date = datetime.now() - timedelta(days=i)
        day_str = day_date.strftime("%Y-%m-%d")
        day_label = day_date.strftime("%a")
        
        day_expense = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user_id,
            Transaction.transaction_type == "expense",
            Transaction.date == day_str
        ).scalar() or 0
        
        daily_data.append({
            "day": day_label,
            "date": day_str,
            "amount": float(day_expense)
        })
    
    # Get transaction count
    transaction_count = Transaction.query.filter_by(
        user_id=current_user_id
    ).count()
    
    # Get average transaction
    avg_transaction = db.session.query(func.avg(Transaction.amount)).filter(
        Transaction.user_id == current_user_id
    ).scalar() or 0
    
    # Get user budget for alerts
    monthly_budget = db.session.query(func.coalesce(func.max(Budget.limit_amount), 50000.0)).filter(
        Budget.user_id == current_user_id,
        Budget.month == datetime.now().strftime("%Y-%m")
    ).scalar()
    
    alert_threshold = monthly_budget * 0.1  # 10% of monthly budget
    
    # Get high amount transactions (expenses > threshold)
    high_amount_txs = Transaction.query.filter(
        Transaction.user_id == current_user_id,
        Transaction.transaction_type == "expense",
        Transaction.amount > alert_threshold
    ).order_by(Transaction.date.desc()).limit(5).all()
    
    high_amount_alerts = len(high_amount_txs) > 0

    # Frontend-ready JSON structure for charts
    return jsonify({
        # Summary stats
        "summary": {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "balance": float(balance),
            "transaction_count": transaction_count,
            "average_transaction": round(float(avg_transaction), 2),
            "monthly_budget": float(monthly_budget),
            "alert_threshold": float(alert_threshold),
            "high_amount_alerts": high_amount_alerts,
            "high_amount_txs": [tx.to_dict() for tx in high_amount_txs]
        },
        # Recent transactions
        "recent_transactions": [t.to_dict() for t in recent_transactions],
        
        # Chart data for Pie/Donut chart - Expenses by category
        "expenses_chart": {
            "labels": category_labels,
            "datasets": [{
                "label": "Expenses by Category",
                "data": category_values,
                "percentages": category_percentages,
                "backgroundColor": [
                    "#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0", 
                    "#9966FF", "#FF9F40", "#FF6384", "#C9CBCF"
                ],
                "borderColor": "#ffffff",
                "borderWidth": 2
            }]
        },
        
        # Chart data for Pie/Donut chart - Income by category
        "income_chart": {
            "labels": income_labels,
            "datasets": [{
                "label": "Income by Category",
                "data": income_values,
                "backgroundColor": [
                    "#4BC0C0", "#36A2EB", "#FFCE56", "#FF6384"
                ],
                "borderColor": "#ffffff",
                "borderWidth": 2
            }]
        },
        
        # Chart data for Line chart - Monthly trends
        "monthly_trend_chart": {
            "labels": [m["month"] for m in monthly_data],
            "datasets": [
                {
                    "label": "Income",
                    "data": [m["income"] for m in monthly_data],
                    "borderColor": "#4BC0C0",
                    "backgroundColor": "rgba(75, 192, 192, 0.1)",
                    "fill": True,
                    "tension": 0.4
                },
                {
                    "label": "Expenses",
                    "data": [m["expense"] for m in monthly_data],
                    "borderColor": "#FF6384",
                    "backgroundColor": "rgba(255, 99, 132, 0.1)",
                    "fill": True,
                    "tension": 0.4
                }
            ]
        },
        
        # Chart data for Bar chart - Daily spending
        "daily_spending_chart": {
            "labels": [d["day"] for d in daily_data],
            "datasets": [{
                "label": "Daily Spending",
                "data": [d["amount"] for d in daily_data],
                "backgroundColor": "#36A2EB",
                "borderColor": "#36A2EB",
                "borderWidth": 1,
                "borderRadius": 5
            }]
        },
        
        # Budget status
        "budget_status": {
            "monthly_budget": 2000.0,
            "spent": float(total_expenses),
            "remaining": max(0, 2000.0 - float(total_expenses)),
            "percentage_used": round((float(total_expenses) / 2000.0) * 100, 1) if total_expenses > 0 else 0
        },
        
        # AI Category prediction for new transactions
        "ai_categories": ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Health", "Income", "Other"]
    }), 200

# AI Category Prediction Endpoint
@dashboard_bp.route("/predict-category", methods=["POST"])
@jwt_required()
def predict_category():
    from flask import request
    data = request.get_json()
    description = data.get("description", "")
    
    if not description:
        return jsonify({"error": "Description is required"}), 400
    
    prediction = predict_category_ai(description)
    return jsonify(prediction), 200

