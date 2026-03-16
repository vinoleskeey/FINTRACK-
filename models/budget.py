from extensions import db
from datetime import datetime

class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    limit_amount = db.Column(db.Float, nullable=False)
    spent_amount = db.Column(db.Float, default=0.0)
    month = db.Column(db.String(7), nullable=False)  # Format: YYYY-MM
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship("User", backref=db.backref("budgets", lazy=True))
    
    def __repr__(self):
        return f"<Budget {self.category} - {self.limit_amount}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category": self.category,
            "limit_amount": self.limit_amount,
            "spent_amount": self.spent_amount,
            "remaining": self.limit_amount - self.spent_amount,
            "month": self.month,
            "percentage_used": (self.spent_amount / self.limit_amount * 100) if self.limit_amount > 0 else 0,
            "is_over_budget": self.spent_amount > self.limit_amount
        }

