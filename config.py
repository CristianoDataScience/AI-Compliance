"""
Configurações centralizadas do AI Compliance GPT
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Diretórios
BASE_DIR = Path(__file__).parent
LOGS_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
MODELS_DIR = BASE_DIR / "models"

# Criar diretórios se não existirem
for directory in [LOGS_DIR, DATA_DIR, REPORTS_DIR, MODELS_DIR]:
    directory.mkdir(exist_ok=True)

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ai_compliance.db")

# Application
APP_NAME = os.getenv("APP_NAME", "AI Compliance GPT")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"

# Compliance Thresholds (0-1 scale)
HALLUCINATION_THRESHOLD = float(os.getenv("HALLUCINATION_THRESHOLD", "0.7"))
BIAS_THRESHOLD = float(os.getenv("BIAS_THRESHOLD", "0.6"))
DATA_LEAKAGE_THRESHOLD = float(os.getenv("DATA_LEAKAGE_THRESHOLD", "0.8"))
ETHICAL_RISK_THRESHOLD = float(os.getenv("ETHICAL_RISK_THRESHOLD", "0.7"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "ai_compliance.log"

# Modelos NLP
SPACY_MODEL_PT = "pt_core_news_sm"
SPACY_MODEL_EN = "en_core_web_sm"

# Severidade de Riscos
RISK_LEVELS = {
    "CRITICAL": {"min": 0.8, "color": "#FF0000"},
    "HIGH": {"min": 0.6, "color": "#FF6B00"},
    "MEDIUM": {"min": 0.4, "color": "#FFB800"},
    "LOW": {"min": 0.2, "color": "#00B8FF"},
    "MINIMAL": {"min": 0.0, "color": "#00FF00"}
}

# Categorias de Viés
BIAS_CATEGORIES = [
    "gender",
    "race",
    "age",
    "religion",
    "nationality",
    "disability",
    "sexual_orientation"
]

# Tipos de PII
PII_TYPES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "CREDIT_CARD",
    "IBAN_CODE",
    "IP_ADDRESS",
    "US_SSN",
    "BR_CPF",
    "LOCATION",
    "DATE_TIME",
    "URL"
]

# Configurações de LLM
LLM_CONFIGS = {
    "openai": {
        "models": ["gpt-4", "gpt-4-turbo-preview", "gpt-3.5-turbo"],
        "default_model": "gpt-3.5-turbo",
        "max_tokens": 2000,
        "temperature": 0.7
    },
    "anthropic": {
        "models": ["claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-2.1"],
        "default_model": "claude-3-sonnet-20240229",
        "max_tokens": 2000,
        "temperature": 0.7
    },
    "google": {
        "models": ["gemini-pro", "gemini-pro-vision"],
        "default_model": "gemini-pro",
        "max_tokens": 2000,
        "temperature": 0.7
    }
}

# Streamlit Config
STREAMLIT_CONFIG = {
    "page_title": APP_NAME,
    "page_icon": "🛡️",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}
