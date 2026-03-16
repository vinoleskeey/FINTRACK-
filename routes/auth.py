from flask import Blueprint, request, jsonify
from extensions import db, bcrypt
from models.user import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta

auth_bp = Blueprint("auth", __name__)

# REGISTER ROUTE
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"error": "Please provide name, email, and password"}), 400

    # Check if user exists
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 400

    # Hash password
    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    # Create user
    new_user = User(name=name, email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


# LOGIN ROUTE - AUTO CLEAR USER TRANSACTIONS
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Please provide email and password"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401
    
    # AUTO CLEAR ALL TRANSACTIONS FOR FRESH START
    from models.transaction import Transaction
    Transaction.query.filter_by(user_id=user.id).delete()
    db.session.commit()
    
    # Create default budget
    from models.budget import Budget
    month = datetime.now().strftime("%Y-%m")
    Budget.query.filter_by(user_id=user.id, month=month).delete()
    
    # Add default General budget ₦50,000
    default_budget = Budget(
        user_id=user.id,
        category="General",
        limit_amount=50000.0,
        spent_amount=0.0,
        month=month
    )
    db.session.add(default_budget)
    db.session.commit()

    # Create JWT token
    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Login successful", 
        "access_token": access_token,
        "name": user.name
    }), 200


# GET CURRENT USER
@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Get transaction count
    from models.transaction import Transaction
    transaction_count = Transaction.query.filter_by(user_id=user_id).count()
    
    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "address": user.address,
        "bio": user.bio,
        "profile_picture": user.profile_picture,
        "date_of_birth": user.date_of_birth.isoformat() if user.date_of_birth else None,
        "occupation": user.occupation,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "transaction_count": transaction_count
    }), 200


# UPDATE PROFILE
@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    data = request.get_json()
    
    if data.get("name"):
        user.name = data["name"]
    if data.get("phone"):
        user.phone = data["phone"]
    if data.get("address"):
        user.address = data["address"]
    if data.get("bio"):
        user.bio = data["bio"]
    if data.get("occupation"):
        user.occupation = data["occupation"]
    if data.get("date_of_birth"):
        from datetime import datetime
        user.date_of_birth = datetime.strptime(data["date_of_birth"], "%Y-%m-%d").date()
    
    db.session.commit()
    
    return jsonify({"message": "Profile updated successfully"}), 200


# FORGOT PASSWORD - Send reset PIN to email
@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json()
    email = data.get("email")
    
    if not email:
        return jsonify({"error": "Please provide email"}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user:
        # Don't reveal if email exists or not
        return jsonify({"message": "If the email exists, a reset PIN will be sent"}), 200
    
    # Generate 6-digit PIN
    import random
    from datetime import datetime, timedelta
    
    reset_pin = str(random.randint(100000, 999999))
    pin_expires = datetime.utcnow() + timedelta(minutes=15)
    
    user.reset_pin = reset_pin
    user.reset_pin_expires = pin_expires
    db.session.commit()
    
    # In production, send email with PIN
    # For demo purposes, we'll return the PIN in the response
    print(f"Password reset PIN for {email}: {reset_pin}")
    
    return jsonify({
        "message": "If the email exists, a reset PIN will be sent",
        "demo_pin": reset_pin  # Remove this in production!
    }), 200


# VERIFY RESET PIN
@auth_bp.route("/verify-pin", methods=["POST"])
def verify_pin():
    data = request.get_json()
    email = data.get("email")
    pin = data.get("pin")
    
    if not email or not pin:
        return jsonify({"error": "Please provide email and PIN"}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user or (user.reset_pin and user.reset_pin.strip() != pin.strip()):
        return jsonify({"error": "Invalid PIN"}), 400
    
    if user.reset_pin_expires and user.reset_pin_expires < datetime.utcnow():
        return jsonify({"error": "PIN has expired"}), 400
    
    return jsonify({"message": "PIN verified successfully"}), 200


# RESET PASSWORD
@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json()
    email = data.get("email")
    pin = data.get("pin")
    new_password = data.get("new_password")
    
    if not email or not pin or not new_password:
        return jsonify({"error": "Please provide email, PIN, and new password"}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user or (user.reset_pin and user.reset_pin.strip() != pin.strip()):
        return jsonify({"error": "Invalid PIN"}), 400
    
    if user.reset_pin_expires and user.reset_pin_expires < datetime.utcnow():
        return jsonify({"error": "PIN has expired"}), 400
    
    # Hash new password
    hashed_password = bcrypt.generate_password_hash(new_password).decode("utf-8")
    user.password_hash = hashed_password
    
    # Clear reset PIN
    user.reset_pin = None
    user.reset_pin_expires = None
    
    db.session.commit()
    
    return jsonify({"message": "Password reset successfully"}), 200
    
