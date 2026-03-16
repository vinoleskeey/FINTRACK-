# AI-Powered Personal Finance & Expense Tracker (FINTRACK)

## Overview
FINTRACK is an AI-powered web application built with Flask for personal finance management. Features include:
- Expense tracking and categorization (with AI support)
- Budget planning and monitoring
- User authentication (JWT)
- Dashboard analytics
- Chatbot integration for spending analysis (mock AI currently)
- Export capabilities
- ML model for predictions (in ML/)

## Tech Stack
- Backend: Flask, SQLAlchemy, Flask-JWT-Extended, Flask-Bcrypt
- Frontend: HTML/CSS/JS (Jinja2 templates), optional React in frontend/
- AI/ML: Custom categorizer, mock chat, scikit-learn model (model.pkl)
- Database: SQLite (instance/finance.db)

## Quick Setup
1. Clone the repo:
   ```
   git clone https://github.com/vinoleskeey/FINTRACK-.git
   cd FINTRACK-
   ```
2. Create virtual environment:
   ```
   python -m venv .venv
   .venv\\Scripts\\activate  # Windows
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Set environment variables (create .env):
   ```
   SECRET_KEY=your-secret-key
   JWT_SECRET_KEY=your-jwt-secret
   DATABASE_URL=sqlite:///instance/finance.db
   ```
5. Migrate database:
   ```
   python migrate_db.py
   ```
6. Run the app:
   ```
   flask run
   ```
   Or: `python app.py`

Open http://localhost:5000

## Project Structure
```
.
├── app.py               # Main Flask app
├── config.py            # Config settings
├── requirements.txt     # Python deps
├── ai/                  # AI modules (categorizer, mock_chat)
├── models/              # SQLAlchemy models
├── routes/              # API endpoints
├── templates/           # HTML templates
├── static/              # CSS/JS/assets
├── ML/                  # ML model and training script
├── frontend/            # Optional React frontend
└── instance/            # SQLite DB (gitignored)
```

## Features
- **Auth**: Register/login with JWT tokens
- **Transactions**: Add/view/edit/delete expenses
- **Budgets**: Set/track budgets
- **Dashboard**: Charts and summaries
- **Chat**: AI-powered spending insights
- **Export**: CSV downloads

## TODO (see TODO.md)
- Enhance AI with real LLM integration
- Improve frontend with React/Vue
- Add mobile responsiveness
- Deploy to Heroku/Vercel

## Contributing
Fork, branch (blackboxai/*), PR to main.

## License
MIT
