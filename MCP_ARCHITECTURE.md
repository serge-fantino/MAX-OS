# Architecture Technique MCP

## 🏗️ Vue d'Ensemble

L'architecture MCP permet d'exposer nos outils Weaviate à des LLMs externes via le protocole Model Context Protocol.

## 📐 Architecture Détaillée

### 1. **Composants Principaux**

```
┌─────────────────────────────────────────────────────────────────┐
│                        Claude Desktop                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Interface     │  │   LLM Claude    │  │   Outils MCP    │ │
│  │   Utilisateur   │  │   Sonnet 4      │  │   (Consommés)   │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ MCP Protocol (JSON-RPC)
                                │ WebSocket/HTTP
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Serveur MCP                               │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Transport     │  │   Sécurité      │  │   Outils        │ │
│  │   Layer         │  │   & Auth        │  │   Registry      │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ API Calls
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend Weaviate                            │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   API REST      │  │   Weaviate      │  │   Base de       │ │
│  │   Endpoints     │  │   Client        │  │   Données       │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 2. **Flux de Données**

#### 2.1 Appel d'Outil
```
1. Utilisateur → Claude Desktop: "Crée une tâche"
2. Claude Desktop → Serveur MCP: JSON-RPC call
3. Serveur MCP → Backend: API call
4. Backend → Weaviate: Database operation
5. Weaviate → Backend: Response
6. Backend → Serveur MCP: Result
7. Serveur MCP → Claude Desktop: JSON-RPC response
8. Claude Desktop → Utilisateur: Confirmation
```

#### 2.2 Gestion des Erreurs
```
1. Erreur Weaviate → Backend: Exception
2. Backend → Serveur MCP: Error response
3. Serveur MCP → Claude Desktop: JSON-RPC error
4. Claude Desktop → Utilisateur: Error message
```

## 🔧 Implémentation Technique

### 1. **Serveur MCP**

#### 1.1 Structure du Projet
```
mcp_server/
├── __init__.py
├── main.py                 # Point d'entrée
├── server.py              # Serveur MCP principal
├── config.py              # Configuration
├── transport/
│   ├── __init__.py
│   ├── websocket.py       # Transport WebSocket
│   ├── http.py           # Transport HTTP
│   └── base.py           # Classe de base
├── tools/
│   ├── __init__.py
│   ├── registry.py       # Registre des outils
│   ├── base.py          # Classe de base pour les outils
│   ├── task_tools.py    # Outils de tâches
│   ├── event_tools.py   # Outils d'événements
│   ├── entity_tools.py  # Outils d'entités
│   └── system_tools.py  # Outils système
├── security/
│   ├── __init__.py
│   ├── auth.py          # Authentification
│   ├── validation.py    # Validation des entrées
│   └── rate_limit.py    # Rate limiting
├── utils/
│   ├── __init__.py
│   ├── logging.py       # Configuration des logs
│   └── errors.py        # Gestion des erreurs
└── tests/
    ├── __init__.py
    ├── test_tools.py    # Tests des outils
    └── test_server.py   # Tests du serveur
```

#### 1.2 Serveur Principal
```python
# mcp_server/server.py
import asyncio
import json
from typing import Dict, Any, List
from mcp import Server, Tool
from mcp.server import stdio
from mcp.types import Tool as MCPTool

from .tools.registry import ToolRegistry
from .security.auth import AuthenticationManager
from .security.validation import InputValidator
from .utils.logging import setup_logging

class WeaviateMCPServer:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.server = Server("weaviate-assistant")
        self.tool_registry = ToolRegistry()
        self.auth_manager = AuthenticationManager(config)
        self.validator = InputValidator()
        self.logger = setup_logging(config)
        
        self._register_tools()
    
    def _register_tools(self):
        """Enregistrer tous les outils MCP"""
        # Outils de tâches
        self.server.register_tool(
            MCPTool(
                name="create_task",
                description="Créer une nouvelle tâche",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "priority": {"type": "string", "enum": ["low", "normal", "high"]},
                        "due_date": {"type": "string", "format": "date-time"},
                        "project_id": {"type": "string"},
                        "person_ids": {"type": "array", "items": {"type": "string"}},
                        "location": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["title"]
                }
            ),
            self._create_task
        )
        
        # Autres outils...
    
    async def _create_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil create_task"""
        try:
            # Validation des entrées
            validated_input = self.validator.validate_task_input(kwargs)
            
            # Appel au backend
            result = await self.tool_registry.create_task(validated_input)
            
            return {
                "success": True,
                "task_id": result["id"],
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
```

### 2. **Transport Layer**

#### 2.1 Transport WebSocket
```python
# mcp_server/transport/websocket.py
import asyncio
import websockets
import json
from typing import Dict, Any

class WebSocketTransport:
    def __init__(self, host: str = "localhost", port: int = 8080):
        self.host = host
        self.port = port
        self.clients = set()
    
    async def handle_client(self, websocket, path):
        """Gérer une connexion client"""
        self.clients.add(websocket)
        try:
            async for message in websocket:
                # Traiter le message MCP
                response = await self.process_message(message)
                await websocket.send(json.dumps(response))
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self.clients.remove(websocket)
    
    async def process_message(self, message: str) -> Dict[str, Any]:
        """Traiter un message MCP"""
        try:
            data = json.loads(message)
            # Logique de traitement...
            return {"result": "success"}
        except Exception as e:
            return {"error": str(e)}
    
    async def start_server(self):
        """Démarrer le serveur WebSocket"""
        async with websockets.serve(self.handle_client, self.host, self.port):
            await asyncio.Future()  # Run forever
```

### 3. **Sécurité**

#### 3.1 Authentification
```python
# mcp_server/security/auth.py
import jwt
import time
from typing import Optional, Dict, Any

class AuthenticationManager:
    def __init__(self, config: Dict[str, Any]):
        self.secret_key = config.get("MCP_AUTH_SECRET")
        self.token_expiry = config.get("MCP_TOKEN_EXPIRY", 3600)
    
    def generate_token(self, client_id: str) -> str:
        """Générer un token JWT"""
        payload = {
            "client_id": client_id,
            "exp": time.time() + self.token_expiry,
            "iat": time.time()
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Valider un token JWT"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
```

#### 3.2 Rate Limiting
```python
# mcp_server/security/rate_limit.py
import time
from collections import defaultdict
from typing import Dict, Tuple

class RateLimiter:
    def __init__(self, max_requests: int = 100, window: int = 60):
        self.max_requests = max_requests
        self.window = window
        self.requests = defaultdict(list)
    
    def is_allowed(self, client_id: str) -> Tuple[bool, int]:
        """Vérifier si le client peut faire une requête"""
        now = time.time()
        client_requests = self.requests[client_id]
        
        # Nettoyer les anciennes requêtes
        client_requests[:] = [req_time for req_time in client_requests 
                             if now - req_time < self.window]
        
        if len(client_requests) >= self.max_requests:
            return False, len(client_requests)
        
        client_requests.append(now)
        return True, len(client_requests)
```

### 4. **Intégration Backend**

#### 4.1 Client Weaviate
```python
# mcp_server/tools/weaviate_client.py
import httpx
from typing import Dict, Any, List, Optional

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
    
    async def search_tasks(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Rechercher des tâches via l'API backend"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/tasks",
                params=filters,
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
```

## 🚀 Déploiement

### 1. **Configuration Docker**

#### 1.1 Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY mcp_server/ ./mcp_server/
COPY backend/ ./backend/

EXPOSE 8080

CMD ["python", "-m", "mcp_server.main"]
```

#### 1.2 docker-compose.yml
```yaml
version: '3.8'

services:
  mcp-server:
    build: .
    ports:
      - "8080:8080"
    environment:
      - WEAVIATE_URL=${WEAVIATE_URL}
      - WEAVIATE_API_KEY=${WEAVIATE_API_KEY}
      - MCP_AUTH_SECRET=${MCP_AUTH_SECRET}
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
```

### 2. **Configuration Claude Desktop**

#### 2.1 Fichier de Configuration
```json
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
```

## 📊 Monitoring et Logs

### 1. **Logging**
```python
# mcp_server/utils/logging.py
import logging
import json
from datetime import datetime

def setup_logging(config: Dict[str, Any]) -> logging.Logger:
    """Configuration des logs"""
    logger = logging.getLogger("mcp_server")
    logger.setLevel(getattr(logging, config.get("LOG_LEVEL", "INFO")))
    
    # Handler pour les fichiers
    file_handler = logging.FileHandler("mcp_server.log")
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    logger.addHandler(file_handler)
    
    return logger

def log_tool_call(tool_name: str, params: Dict[str, Any], result: Dict[str, Any]):
    """Logger un appel d'outil"""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "tool": tool_name,
        "params": params,
        "result": result
    }
    logger.info(json.dumps(log_entry))
```

### 2. **Métriques**
```python
# mcp_server/utils/metrics.py
from collections import defaultdict
import time

class MetricsCollector:
    def __init__(self):
        self.tool_calls = defaultdict(int)
        self.response_times = defaultdict(list)
        self.errors = defaultdict(int)
    
    def record_tool_call(self, tool_name: str, duration: float, success: bool):
        """Enregistrer une métrique d'appel d'outil"""
        self.tool_calls[tool_name] += 1
        self.response_times[tool_name].append(duration)
        
        if not success:
            self.errors[tool_name] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtenir les statistiques"""
        stats = {}
        for tool_name in self.tool_calls:
            times = self.response_times[tool_name]
            stats[tool_name] = {
                "calls": self.tool_calls[tool_name],
                "avg_response_time": sum(times) / len(times) if times else 0,
                "errors": self.errors[tool_name]
            }
        return stats
```

## 🔍 Tests

### 1. **Tests Unitaires**
```python
# tests/test_tools.py
import pytest
from mcp_server.tools.task_tools import TaskTools

class TestTaskTools:
    def test_create_task(self):
        """Test de création de tâche"""
        tool = TaskTools()
        result = tool.create_task(
            title="Test Task",
            description="Test Description",
            priority="high"
        )
        assert result["success"] is True
        assert "task_id" in result
    
    def test_search_tasks(self):
        """Test de recherche de tâches"""
        tool = TaskTools()
        result = tool.search_tasks({"priority": "high"})
        assert isinstance(result, list)
```

### 2. **Tests d'Intégration**
```python
# tests/test_integration.py
import pytest
import asyncio
from mcp_server.server import WeaviateMCPServer

class TestMCPIntegration:
    @pytest.mark.asyncio
    async def test_mcp_server_startup(self):
        """Test de démarrage du serveur MCP"""
        config = {
            "WEAVIATE_URL": "http://localhost:8000",
            "WEAVIATE_API_KEY": "test-key"
        }
        server = WeaviateMCPServer(config)
        # Test de démarrage...
```

---

*Cette architecture technique fournit une base solide pour l'implémentation du serveur MCP et son intégration avec Claude Desktop.*
