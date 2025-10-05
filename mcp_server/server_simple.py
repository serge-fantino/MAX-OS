#!/usr/bin/env python3
"""
Serveur MCP simplifié pour Weaviate
"""
import asyncio
import json
import logging
from typing import Dict, Any, List, Optional

from mcp.server import Server
from mcp.server import stdio
from mcp.types import Tool

from mcp_server.config import MCPConfig
from mcp_server.tools.weaviate_client import WeaviateClient
from mcp_server.tools.task_tools import TaskTools
from mcp_server.tools.event_tools import EventTools
from mcp_server.tools.entity_tools import EntityTools
from mcp_server.tools.system_tools import SystemTools

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Variables globales pour les outils
weaviate_client = None
task_tools = None
event_tools = None
entity_tools = None
system_tools = None

# Définir les outils MCP
TOOLS = [
    Tool(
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
                },
                "due_date": {
                    "type": "string",
                    "format": "date-time",
                    "description": "Date d'échéance (format ISO)"
                },
                "project_id": {
                    "type": "string",
                    "description": "ID du projet associé"
                },
                "person_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Liste des IDs des personnes assignées"
                },
                "location": {
                    "type": "string",
                    "description": "Lieu de la tâche"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Liste des tags"
                }
            },
            "required": ["title"]
        }
    ),
    Tool(
        name="search_tasks",
        description="Rechercher des tâches dans le système",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Terme de recherche"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "normal", "high"],
                    "description": "Filtrer par priorité"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "completed", "cancelled"],
                    "description": "Filtrer par statut"
                },
                "project_id": {
                    "type": "string",
                    "description": "Filtrer par projet"
                },
                "limit": {
                    "type": "integer",
                    "description": "Nombre maximum de résultats",
                    "default": 20
                }
            }
        }
    ),
    Tool(
        name="get_task",
        description="Récupérer une tâche par son ID",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID de la tâche"
                }
            },
            "required": ["task_id"]
        }
    ),
    Tool(
        name="update_task",
        description="Modifier une tâche existante",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID de la tâche à modifier"
                },
                "title": {
                    "type": "string",
                    "description": "Nouveau titre"
                },
                "description": {
                    "type": "string",
                    "description": "Nouvelle description"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "normal", "high"],
                    "description": "Nouvelle priorité"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "completed", "cancelled"],
                    "description": "Nouveau statut"
                },
                "due_date": {
                    "type": "string",
                    "format": "date-time",
                    "description": "Nouvelle date d'échéance"
                },
                "project_id": {
                    "type": "string",
                    "description": "Nouveau projet"
                },
                "person_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Nouvelles personnes assignées"
                },
                "location": {
                    "type": "string",
                    "description": "Nouveau lieu"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Nouveaux tags"
                }
            },
            "required": ["task_id"]
        }
    ),
    Tool(
        name="delete_task",
        description="Supprimer une tâche",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "string",
                    "description": "ID de la tâche à supprimer"
                }
            },
            "required": ["task_id"]
        }
    )
]

async def handle_tool_call(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Gérer les appels d'outils"""
    global task_tools
    
    try:
        logger.info(f"Appel de l'outil {tool_name} avec les arguments: {arguments}")
        
        if tool_name == "create_task":
            result = await task_tools.create_task(**arguments)
        elif tool_name == "search_tasks":
            result = await task_tools.search_tasks(**arguments)
        elif tool_name == "get_task":
            result = await task_tools.get_task(**arguments)
        elif tool_name == "update_task":
            result = await task_tools.update_task(**arguments)
        elif tool_name == "delete_task":
            result = await task_tools.delete_task(**arguments)
        else:
            result = {"success": False, "error": f"Outil inconnu: {tool_name}"}
        
        logger.info(f"Résultat de {tool_name}: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Erreur dans {tool_name}: {e}")
        return {"success": False, "error": str(e)}

async def main():
    """Fonction principale"""
    global weaviate_client, task_tools
    
    try:
        # Charger la configuration
        config = MCPConfig()
        logger.info("=== Démarrage du serveur MCP Weaviate ===")
        logger.info(f"Configuration: {config.to_dict()}")
        
        # Initialiser le client Weaviate
        weaviate_client = WeaviateClient(config.weaviate_url, config.weaviate_api_key)
        task_tools = TaskTools(weaviate_client)
        
        # Créer le serveur MCP
        server = Server(config.server_name)
        
        # Enregistrer les outils
        @server.list_tools()
        async def list_tools() -> List[Tool]:
            return TOOLS
        
        # Gérer les appels d'outils
        @server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
            result = await handle_tool_call(name, arguments)
            return [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]
        
        # Démarrer le serveur
        async with stdio.stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
            
    except KeyboardInterrupt:
        logger.info("Arrêt du serveur MCP")
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
