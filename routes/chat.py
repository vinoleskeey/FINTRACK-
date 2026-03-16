from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.transaction import Transaction
from models.budget import Budget
from models.chat_session import ChatSession, ChatMessage
from datetime import datetime
from config import Config
from ai.mock_chat import get_mock_response
import uuid

chat_bp = Blueprint("chat", __name__)

def get_user_financial_context(user_id):
    """Get user's financial summary for context"""
    month = datetime.now().strftime("%Y-%m")
    transactions = Transaction.query.filter_by(user_id=user_id).filter(
        Transaction.date.like(f"{month}%")
    ).all()
    
    total_income = sum(t.amount for t in transactions if t.transaction_type == "income")
    total_expense = sum(t.amount for t in transactions if t.transaction_type == "expense")
    balance = total_income - total_expense
    
    category_spending = {}
    for t in transactions:
        if t.transaction_type == "expense":
            category_spending[t.category] = category_spending.get(t.category, 0) + t.amount
    
    top_category = max(category_spending, key=category_spending.get) if category_spending else "None"
    
    budget = Budget.query.filter_by(user_id=user_id, month=month).first()
    budget_remaining = budget.limit_amount - budget.spent_amount if budget else 50000
    
    return f"""
Current Month ({month}):
- Total Income: ₦{total_income:,.0f}
- Total Expenses: ₦{total_expense:,.0f}  
- Balance: ₦{balance:,.0f}
- Top Spending Category: {top_category}
- Budget Remaining: ₦{budget_remaining:,.0f}

Recent Transactions: {len(transactions)} total
"""

@chat_bp.route("/sessions", methods=["GET"])
@jwt_required()
def get_chat_sessions():
    user_id = get_jwt_identity()
    sessions = ChatSession.query.filter_by(user_id=user_id).order_by(ChatSession.updated_at.desc()).limit(10).all()
    return jsonify([{
        'id': s.session_id,
        'title': s.title,
        'updated_at': s.updated_at.isoformat()
    } for s in sessions])

@chat_bp.route("/sessions", methods=["POST"])
@jwt_required()
def create_session():
    user_id = get_jwt_identity()
    session_id = str(uuid.uuid4())[:8]
    session = ChatSession(user_id=user_id, session_id=session_id)
    db.session.add(session)
    db.session.commit()
    return jsonify({'session_id': session_id})

@chat_bp.route("/chat", methods=["POST"])
@jwt_required()
def financial_chat():
    data = request.get_json()
    user_id = get_jwt_identity()
    session_id = data.get('session_id', str(uuid.uuid4())[:8])
    
    # Create session if new
    session = ChatSession.query.filter_by(user_id=user_id, session_id=session_id).first()
    if not session:
        session = ChatSession(user_id=user_id, session_id=session_id)
        db.session.add(session)
    
    message = data.get("message", "")
    
    # Get conversation history
    history = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).limit(10).all()
    
    # Build context
    context = get_user_financial_context(user_id)
    
    # Mock AI response
    ai_response = get_mock_response(message, context)
    
    # Save messages
    user_msg = ChatMessage(session_id=session_id, role="user", content=message)
    ai_msg = ChatMessage(session_id=session_id, role="assistant", content=ai_response)
    
    db.session.add(user_msg)
    db.session.add(ai_msg)
    session.updated_at = datetime.utcnow()
    db.session.commit()
    
    # Update session title based on first message
    if len(session.title) == 9:  # Default
        session.title = message[:40] + "..." if len(message) > 40 else message
        db.session.commit()
    
    return jsonify({
        "response": ai_response,
        "session_id": session_id
    })

@chat_bp.route("/session/<session_id>/messages", methods=["GET"])
@jwt_required()
def get_session_messages(session_id):
    user_id = get_jwt_identity()
    session = ChatSession.query.filter_by(user_id=user_id, session_id=session_id).first()
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    messages = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()
    
    return jsonify([{
        "role": m.role,
        "content": m.content,
        "created_at": m.created_at.isoformat()
    } for m in messages])

@chat_bp.route("/insights", methods=["GET"])
@jwt_required()
def get_insights():
    user_id = get_jwt_identity()
    month = datetime.now().strftime("%Y-%m")
    
    transactions = Transaction.query.filter_by(user_id=user_id).filter(
        Transaction.date.like(f"{month}%")
    ).all()
    
    expense_by_category = {}
    for t in transactions:
        if t.transaction_type == "expense":
            expense_by_category[t.category] = expense_by_category.get(t.category, 0) + t.amount
    
    return jsonify({
        "spending_insights": expense_by_category,
        "recommendations": generate_recommendations(expense_by_category)
    })

def generate_recommendations(spending):
    recs = []
    if spending.get("Food", 0) > 15000:
        recs.append("Cook 3x/week to save ₦10k+ on food")
    if spending.get("Transport", 0) > 10000:
        recs.append("Monthly bus pass saves 30% on transport")
    if sum(spending.values()) > 30000:
        recs.append("Review subscriptions - cancel unused services")
    return recs

