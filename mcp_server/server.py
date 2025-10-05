import asyncio
import logging
from typing import Dict, Any, List, Optional

from mcp.server import Server
from mcp.server import stdio
from mcp.types import Tool as MCPTool

from .config import MCPConfig
from .tools.weaviate_client import WeaviateClient
from .tools.task_tools import TaskTools

class WeaviateMCPServer:
    """Serveur MCP pour exposer les outils Weaviate"""
    
    def __init__(self, config: MCPConfig):
        self.config = config
        self.server = Server(config.server_name)
        self.logger = logging.getLogger(__name__)
        
        # Initialiser le client Weaviate
        self.weaviate_client = WeaviateClient(
            config.weaviate_url,
            config.weaviate_api_key
        )
        
        # Initialiser les outils
        self.task_tools = TaskTools(self.weaviate_client)
        
        # Enregistrer les outils MCP
        self._register_tools()
    
    def _register_tools(self):
        """Enregistrer tous les outils MCP"""
        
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
            self._create_task
        )
        
        # Outil search_tasks
        self.server.register_tool(
            MCPTool(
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
            self._search_tasks
        )
        
        # Outil get_task
        self.server.register_tool(
            MCPTool(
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
            self._get_task
        )
        
        # Outil update_task
        self.server.register_tool(
            MCPTool(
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
            self._update_task
        )
        
        # Outil delete_task
        self.server.register_tool(
            MCPTool(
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
            ),
            self._delete_task
        )
    
    # Implémentations des outils
    
    async def _create_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil create_task"""
        try:
            self.logger.info(f"Création de tâche: {kwargs}")
            result = await self.task_tools.create_task(**kwargs)
            self.logger.info(f"Résultat: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Erreur create_task: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search_tasks(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil search_tasks"""
        try:
            self.logger.info(f"Recherche de tâches: {kwargs}")
            result = await self.task_tools.search_tasks(**kwargs)
            self.logger.info(f"Résultat: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Erreur search_tasks: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil get_task"""
        try:
            self.logger.info(f"Récupération de tâche: {kwargs}")
            result = await self.task_tools.get_task(**kwargs)
            self.logger.info(f"Résultat: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Erreur get_task: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil update_task"""
        try:
            self.logger.info(f"Modification de tâche: {kwargs}")
            result = await self.task_tools.update_task(**kwargs)
            self.logger.info(f"Résultat: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Erreur update_task: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _delete_task(self, **kwargs) -> Dict[str, Any]:
        """Implémentation de l'outil delete_task"""
        try:
            self.logger.info(f"Suppression de tâche: {kwargs}")
            result = await self.task_tools.delete_task(**kwargs)
            self.logger.info(f"Résultat: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Erreur delete_task: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def run(self):
        """Démarrer le serveur MCP"""
        self.logger.info("Démarrage du serveur MCP Weaviate")
        
        async with stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )
