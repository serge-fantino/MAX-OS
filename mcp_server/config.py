import os
from typing import Dict, Any

class MCPConfig:
    """Configuration simple pour le serveur MCP"""
    
    def __init__(self):
        # Configuration Weaviate (utilise les mêmes variables que le backend)
        self.weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8000")
        self.weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        
        # Configuration MCP
        self.server_name = "weaviate-assistant"
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "weaviate_url": self.weaviate_url,
            "weaviate_api_key": self.weaviate_api_key,
            "server_name": self.server_name,
            "log_level": self.log_level
        }
