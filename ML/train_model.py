"""
AI Category Prediction Model for Finance Tracker
Trains a model to predict transaction categories based on description
"""

import pickle
import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import numpy as np

# Training data - sample transactions with descriptions and categories
TRAINING_DATA = [
    # Food & Dining
    ("lunch at mcdonald", "Food"),
    ("dinner at restaurant", "Food"),
    ("coffee from starbucks", "Food"),
    ("grocery shopping walmart", "Food"),
    ("pizza delivery", "Food"),
    ("breakfast at cafe", "Food"),
    ("food delivery uber eats", "Food"),
    ("grubhub order", "Food"),
    ("grocery costco", "Food"),
    ("supermarket", "Food"),
    # Transport
    ("uber ride", "Transport"),
    ("lyft trip", "Transport"),
    ("gas station", "Transport"),
    ("shell gas", "Transport"),
    ("bp gas", "Transport"),
    ("subway fare", "Transport"),
    ("bus ticket", "Transport"),
    ("train ticket", "Transport"),
    ("parking fee", "Transport"),
    ("toll road", "Transport"),
    ("car wash", "Transport"),
    ("auto repair", "Transport"),
    # Shopping
    ("amazon purchase", "Shopping"),
    ("walmart shopping", "Shopping"),
    ("target store", "Shopping"),
    ("best buy", "Shopping"),
    ("clothing store", "Shopping"),
    ("shoes purchase", "Shopping"),
    ("electronics", "Shopping"),
    ("home depot", "Shopping"),
    ("lowes", "Shopping"),
    ("ebay order", "Shopping"),
    # Entertainment
    ("netflix subscription", "Entertainment"),
    ("spotify premium", "Entertainment"),
    ("movie theater", "Entertainment"),
    ("concert tickets", "Entertainment"),
    ("hulu subscription", "Entertainment"),
    ("disney plus", "Entertainment"),
    ("gaming purchase", "Entertainment"),
    ("steam game", "Entertainment"),
    ("playstation store", "Entertainment"),
    ("xbox live", "Entertainment"),
    # Bills & Utilities
    ("electric bill", "Bills"),
    ("water bill", "Bills"),
    ("internet bill", "Bills"),
    ("phone bill", "Bills"),
    ("gas bill", "Bills"),
    ("cable tv", "Bills"),
    ("insurance payment", "Bills"),
    ("rent payment", "Bills"),
    ("mortgage", "Bills"),
    ("hoa fees", "Bills"),
    # Health
    ("pharmacy", "Health"),
    ("cvs pharmacy", "Health"),
    ("walgreens", "Health"),
    ("doctor visit", "Health"),
    ("dental checkup", "Health"),
    ("gym membership", "Health"),
    ("fitness center", "Health"),
    ("hospital bill", "Health"),
    ("medical", "Health"),
    ("prescription", "Health"),
    # Income
    ("salary deposit", "Income"),
    ("payroll", "Income"),
    ("direct deposit", "Income"),
    ("monthly salary", "Income"),
    ("bonus", "Income"),
    ("commission", "Income"),
    ("investment dividend", "Income"),
    ("interest income", "Income"),
    ("rental income", "Income"),
    ("freelance payment", "Income"),
    # Other
    ("miscellaneous", "Other"),
    ("atm withdrawal", "Other"),
    ("bank fee", "Other"),
    ("wire transfer", "Other"),
    ("money order", "Other"),
    ("check deposit", "Other"),
]

def train_model():
    """Train the category prediction model"""
    print("Training AI Category Prediction Model...")
    
    # Prepare data
    descriptions = [item[0] for item in TRAINING_DATA]
    categories = [item[1] for item in TRAINING_DATA]
    
    # Create TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=500,
        stop_words='english'
    )
    
    # Transform text to features
    X = vectorizer.fit_transform(descriptions)
    y = np.array(categories)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train Naive Bayes classifier
    model = MultinomialNB(alpha=0.1)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy * 100:.2f}%")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save model and vectorizer
    model_data = {
        'model': model,
        'vectorizer': vectorizer,
        'categories': list(set(categories))
    }
    
    # Save to pickle file
    with open('ML/model.pkl', 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"\nModel saved to ML/model.pkl")
    print(f"Categories: {model_data['categories']}")
    
    return model_data

def load_model():
    """Load the trained model"""
    model_path = 'ML/model.pkl'
    
    if not os.path.exists(model_path):
        print("Model not found. Training new model...")
        return train_model()
    
    with open(model_path, 'rb') as f:
        model_data = pickle.load(f)
    
    return model_data

def predict_category(description):
    """Predict category for a transaction description"""
    try:
        model_data = load_model()
        model = model_data['model']
        vectorizer = model_data['vectorizer']
        
        # Transform description
        X = vectorizer.transform([description.lower()])
        
        # Predict
        category = model.predict(X)[0]
        
        # Get probability
        probabilities = model.predict_proba(X)[0]
        confidence = max(probabilities) * 100
        
        return {
            'category': category,
            'confidence': round(confidence, 2)
        }
    except Exception as e:
        print(f"Error predicting category: {e}")
        return {
            'category': 'Other',
            'confidence': 0
        }

if __name__ == "__main__":
    train_model()
    
    # Test predictions
    print("\n--- Testing Model ---")
    test_descriptions = [
        "coffee at starbucks",
        "uber ride to airport",
        "netflix subscription",
        "salary deposit"
    ]
    
    for desc in test_descriptions:
        result = predict_category(desc)
        print(f"'{desc}' -> {result['category']} ({result['confidence']}% confidence)")
