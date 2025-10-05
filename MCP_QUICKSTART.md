# MCP Quick Start Guide

## 🚀 Démarrage Rapide

Ce guide vous permet de démarrer rapidement avec l'implémentation MCP pour exposer nos outils Weaviate à Claude Desktop.

## 📋 Prérequis

- Python 3.11+
- Claude Desktop installé
- Backend Weaviate fonctionnel
- Accès à Weaviate Cloud

## ⚡ Installation Express

### 1. **Setup du Projet MCP**

```bash
# Cloner le projet (si pas déjà fait)
git clone <your-repo>
cd weaviate

# Créer la branche MCP
git checkout -b feature-MCP

# Créer la structure MCP
mkdir mcp_server
cd mcp_server

# Créer les dossiers
mkdir -p transport tools security utils tests

# Créer les fichiers __init__.py
touch __init__.py transport/__init__.py tools/__init__.py security/__init__.py utils/__init__.py tests/__init__.py
```

### 2. **Installation des Dépendances**

```bash
# Créer requirements.txt
cat > requirements.txt << EOF
mcp-python>=0.1.0
websockets>=11.0
httpx>=0.25.0
pydantic>=2.0.0
python-dotenv>=1.0.0
pytest>=7.0.0
pytest-asyncio>=0.21.0
EOF

# Installer les dépendances
pip install -r requirements.txt
```

### 3. **Configuration de Base**

```bash
# Créer le fichier de configuration
cat > config.py << EOF
import os
from typing import Dict, Any

class MCPConfig:
    def __init__(self):
        self.weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8000")
        self.weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        self.mcp_port = int(os.getenv("MCP_PORT", "8080"))
        self.mcp_host = os.getenv("MCP_HOST", "localhost")
        self.mcp_transport = os.getenv("MCP_TRANSPORT", "websocket")
        self.mcp_auth_secret = os.getenv("MCP_AUTH_SECRET", "default-secret")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "weaviate_url": self.weaviate_url,
            "weaviate_api_key": self.weaviate_api_key,
            "mcp_port": self.mcp_port,
            "mcp_host": self.mcp_host,
            "mcp_transport": self.mcp_transport,
            "mcp_auth_secret": self.mcp_auth_secret,
            "log_level": self.log_level
        }
EOF
```

### 4. **Serveur MCP Minimal**

```bash
# Créer le serveur principal
cat > server.py << EOF
import asyncio
import json
import logging
from typing import Dict, Any, List
from mcp import Server
from mcp.server import stdio
from mcp.types import Tool as MCPTool

from .config import MCPConfig

class WeaviateMCPServer:
    def __init__(self, config: MCPConfig):
        self.config = config
        self.server = Server("weaviate-assistant")
        self.logger = logging.getLogger(__name__)
        
        self._register_tools()
    
    def _register_tools(self):
        """Enregistrer les outils MCP"""
        # Outil create_task
        self.server.register_tool(
            MCPTool(
                name="create_task",
                description="Créer une nouvelle tâche dans le système",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Titre de la tâche"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description de la tâche"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "normal", "high"],
                            "description": "Priorité de la tâche"
                        }
                    },
                    "required": ["title"]
                }
            ),
            self._create_task
        )
    
    async def _create_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil create_task"""
        try:
            self.logger.info(f"Création de tâche: {kwargs}")
            
            # Simulation de création (à remplacer par l'appel API réel)
            task_id = f"task-{len(kwargs)}"
            
            return {
                "success": True,
                "task_id": task_id,
                "message": "Tâche créée avec succès"
            }
        except Exception as e:
            self.logger.error(f"Erreur create_task: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def run(self):
        """Démarrer le serveur MCP"""
        async with stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

async def main():
    config = MCPConfig()
    server = WeaviateMCPServer(config)
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())
EOF
```

### 5. **Point d'Entrée**

```bash
# Créer main.py
cat > main.py << EOF
#!/usr/bin/env python3
"""
Point d'entrée pour le serveur MCP Weaviate
"""
import asyncio
import logging
from server import WeaviateMCPServer
from config import MCPConfig

def setup_logging(config: MCPConfig):
    """Configuration des logs"""
    logging.basicConfig(
        level=getattr(logging, config.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

async def main():
    """Fonction principale"""
    config = MCPConfig()
    setup_logging(config)
    
    server = WeaviateMCPServer(config)
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())
EOF
```

## 🔧 Configuration Claude Desktop

### 1. **Fichier de Configuration**

```bash
# Créer le fichier de configuration Claude Desktop
cat > claude_desktop_config.json << EOF
{
  "mcpServers": {
    "weaviate-assistant": {
      "command": "python",
      "args": ["-m", "mcp_server.main"],
      "env": {
        "WEAVIATE_URL": "http://localhost:8000",
        "WEAVIATE_API_KEY": "your-api-key",
        "MCP_AUTH_SECRET": "your-secret-key"
      }
    }
  }
}
EOF
```

### 2. **Installation dans Claude Desktop**

```bash
# Copier la configuration dans Claude Desktop
# Sur macOS:
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json

# Sur Windows:
# Copier dans %APPDATA%\Claude\claude_desktop_config.json

# Sur Linux:
# Copier dans ~/.config/claude/claude_desktop_config.json
```

## 🧪 Test Rapide

### 1. **Test du Serveur MCP**

```bash
# Tester le serveur MCP
cd mcp_server
python main.py

# Dans un autre terminal, tester la connexion
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | python main.py
```

### 2. **Test avec Claude Desktop**

1. Ouvrir Claude Desktop
2. Vérifier que le serveur MCP est connecté
3. Tester avec: "Crée une tâche pour tester le système MCP"

## 🚀 Développement Rapide

### 1. **Ajouter un Nouvel Outil**

```python
# Dans server.py, ajouter:
self.server.register_tool(
    MCPTool(
        name="search_tasks",
        description="Rechercher des tâches",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "priority": {"type": "string", "enum": ["low", "normal", "high"]}
            }
        }
    ),
    self._search_tasks
)

async def _search_tasks(self, **kwargs) -> Dict[str, Any]:
    """Rechercher des tâches"""
    try:
        # Implémentation...
        return {"success": True, "tasks": []}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

### 2. **Intégration avec le Backend**

```python
# Créer tools/weaviate_client.py
import httpx
from typing import Dict, Any

class WeaviateClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Créer une tâche via l'API backend"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/tasks",
                json=task_data,
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
```

## 📊 Monitoring

### 1. **Logs**

```bash
# Voir les logs en temps réel
tail -f mcp_server.log

# Filtrer les logs par niveau
grep "ERROR" mcp_server.log
```

### 2. **Métriques**

```python
# Ajouter des métriques dans server.py
import time
from collections import defaultdict

class MetricsCollector:
    def __init__(self):
        self.tool_calls = defaultdict(int)
        self.response_times = defaultdict(list)
    
    def record_call(self, tool_name: str, duration: float):
        self.tool_calls[tool_name] += 1
        self.response_times[tool_name].append(duration)
```

## 🔍 Dépannage

### 1. **Problèmes Courants**

```bash
# Vérifier la configuration
python -c "from config import MCPConfig; print(MCPConfig().to_dict())"

# Tester la connexion Weaviate
python -c "import httpx; print(httpx.get('http://localhost:8000/health'))"

# Vérifier les logs
grep "ERROR" mcp_server.log
```

### 2. **Debug**

```python
# Ajouter du debug dans server.py
import logging
logging.basicConfig(level=logging.DEBUG)

# Ou utiliser des print statements
print(f"DEBUG: Création de tâche avec {kwargs}")
```

## 📚 Prochaines Étapes

1. **Implémenter tous les outils** (voir `MCP_IMPLEMENTATION_PLAN.md`)
2. **Ajouter la sécurité** (authentification, rate limiting)
3. **Optimiser les performances**
4. **Ajouter des tests automatisés**
5. **Documenter l'API**

## 🆘 Support

- Consulter `MCP_SPECIFICATION.md` pour les détails
- Voir `MCP_ARCHITECTURE.md` pour l'architecture
- Suivre `MCP_IMPLEMENTATION_PLAN.md` pour le développement complet

---

*Ce guide vous permet de démarrer rapidement avec MCP. Pour une implémentation complète, suivez le plan détaillé.*
