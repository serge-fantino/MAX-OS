"""
Configuration du projet - charge les variables d'environnement
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Configuration globale de l'application"""
    
    # API Keys
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    WEAVIATE_URL = os.getenv('WEAVIATE_URL')
    WEAVIATE_API_KEY = os.getenv('WEAVIATE_API_KEY')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')  # Optionnel
    
    # Claude Configuration
    CLAUDE_MODEL = "claude-sonnet-4-20250514"
    CLAUDE_MAX_TOKENS = 4096
    CLAUDE_TEMPERATURE = 0.7
    
    # Conversation
    MAX_CONVERSATION_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', '10'))
    
    # Tasks
    DEFAULT_TASK_LIMIT = int(os.getenv('DEFAULT_TASK_LIMIT', '20'))
    
    @classmethod
    def validate(cls):
        """Valide que toutes les clés nécessaires sont présentes"""
        missing = []
        
        if not cls.ANTHROPIC_API_KEY:
            missing.append('ANTHROPIC_API_KEY')
        
        if not cls.WEAVIATE_URL:
            missing.append('WEAVIATE_URL')
        
        # Pour Weaviate local, la clé API peut être vide
        if not cls.WEAVIATE_API_KEY and not cls.WEAVIATE_URL.startswith('http://localhost'):
            missing.append('WEAVIATE_API_KEY')
        
        if missing:
            raise ValueError(
                f"Variables d'environnement manquantes: {', '.join(missing)}\n"
                f"Veuillez créer un fichier .env à partir de .env.example"
            )
        
        return True

