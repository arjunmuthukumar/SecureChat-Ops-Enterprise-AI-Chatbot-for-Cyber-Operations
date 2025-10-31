import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-prod'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-change-in-prod'
    OLLAMA_BASE_URL = 'http://localhost:11434'  # Default Ollama endpoint
    # Sample playbooks path
    PLAYBOOKS_PATH = 'playbooks.json'