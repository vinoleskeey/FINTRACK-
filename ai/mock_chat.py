
def get_mock_response(message, context):
    if 'spending' in message.lower():
        return f"""📊 Spending Analysis (Mock):
{context}
Recommendation: Track categories, aim 50/30/20 budget."""

    if 'investment' in message.lower():
        return """💰 Investment Advice (Mock):
1. PiggyVest - 10% savings 
2. Opay Invest - ₦5k start
3. Cowrywise - Mutual funds
Start small!"""
    
    return "Great question! Add more transactions for better analysis."

