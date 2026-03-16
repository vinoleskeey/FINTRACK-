import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret_key")
    SQLALCHEMY_DATABASE_URI = "sqlite:///finance.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt_secret_key")
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'AIzaSyBqkziTavXxsV4nYYGwvB-1e8hbImA-ERU')
