import os
import secrets

from dotenv import load_dotenv

load_dotenv()

# Без SECRET_KEY ключ случайный: после перезапуска придётся войти заново
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://notes:notes@localhost:5430/notes")
TOKEN_HOURS = 24
