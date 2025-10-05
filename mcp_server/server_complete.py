#!/usr/bin/env python3
"""
Serveur MCP complet pour Weaviate avec tous les outils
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

# Définir tous les outils MCP
TOOLS = [
    # === TÂCHES ===
    Tool(
        name="create_task",
        description="Créer une nouvelle tâche dans le système",
        inputSchema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Titre de la tâche"},
                "description": {"type": "string", "description": "Description de la tâche"},
                "priority": {"type": "string", "enum": ["low", "normal", "high"], "description": "Priorité de la tâche"},
                "due_date": {"type": "string", "format": "date-time", "description": "Date d'échéance (format ISO)"},
                "project_id": {"type": "string", "description": "ID du projet associé"},
                "person_ids": {"type": "array", "items": {"type": "string"}, "description": "Liste des IDs des personnes assignées"},
                "location": {"type": "string", "description": "Lieu de la tâche"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Liste des tags"}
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
                "query": {"type": "string", "description": "Terme de recherche"},
                "priority": {"type": "string", "enum": ["low", "normal", "high"], "description": "Filtrer par priorité"},
                "status": {"type": "string", "enum": ["pending", "in_progress", "completed", "cancelled"], "description": "Filtrer par statut"},
                "project_id": {"type": "string", "description": "Filtrer par projet"},
                "limit": {"type": "integer", "description": "Nombre maximum de résultats", "default": 20}
            }
        }
    ),
    Tool(
        name="get_task",
        description="Récupérer une tâche par son ID",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "string", "description": "ID de la tâche"}},
            "required": ["task_id"]
        }
    ),
    Tool(
        name="update_task",
        description="Modifier une tâche existante",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "ID de la tâche à modifier"},
                "title": {"type": "string", "description": "Nouveau titre"},
                "description": {"type": "string", "description": "Nouvelle description"},
                "priority": {"type": "string", "enum": ["low", "normal", "high"], "description": "Nouvelle priorité"},
                "status": {"type": "string", "enum": ["pending", "in_progress", "completed", "cancelled"], "description": "Nouveau statut"},
                "due_date": {"type": "string", "format": "date-time", "description": "Nouvelle date d'échéance"},
                "project_id": {"type": "string", "description": "Nouveau projet"},
                "person_ids": {"type": "array", "items": {"type": "string"}, "description": "Nouvelles personnes assignées"},
                "location": {"type": "string", "description": "Nouveau lieu"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Nouveaux tags"}
            },
            "required": ["task_id"]
        }
    ),
    Tool(
        name="delete_task",
        description="Supprimer une tâche",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "string", "description": "ID de la tâche à supprimer"}},
            "required": ["task_id"]
        }
    ),
    
    # === ÉVÉNEMENTS ===
    Tool(
        name="create_event",
        description="Créer un nouvel événement dans le système",
        inputSchema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Titre de l'événement"},
                "description": {"type": "string", "description": "Description de l'événement"},
                "start_date": {"type": "string", "format": "date-time", "description": "Date de début (format ISO)"},
                "duration": {"type": "integer", "description": "Durée en minutes", "default": 60},
                "location": {"type": "string", "description": "Lieu de l'événement"},
                "project_id": {"type": "string", "description": "ID du projet associé"},
                "person_ids": {"type": "array", "items": {"type": "string"}, "description": "Liste des IDs des participants"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Liste des tags"}
            },
            "required": ["title"]
        }
    ),
    Tool(
        name="search_events",
        description="Rechercher des événements dans le système",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Terme de recherche"},
                "start_date": {"type": "string", "format": "date-time", "description": "Date de début (format ISO)"},
                "end_date": {"type": "string", "format": "date-time", "description": "Date de fin (format ISO)"},
                "project_id": {"type": "string", "description": "Filtrer par projet"},
                "location": {"type": "string", "description": "Filtrer par lieu"},
                "limit": {"type": "integer", "description": "Nombre maximum de résultats", "default": 20}
            }
        }
    ),
    Tool(
        name="get_event",
        description="Récupérer un événement par son ID",
        inputSchema={
            "type": "object",
            "properties": {"event_id": {"type": "string", "description": "ID de l'événement"}},
            "required": ["event_id"]
        }
    ),
    Tool(
        name="update_event",
        description="Modifier un événement existant",
        inputSchema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "ID de l'événement à modifier"},
                "title": {"type": "string", "description": "Nouveau titre"},
                "description": {"type": "string", "description": "Nouvelle description"},
                "start_date": {"type": "string", "format": "date-time", "description": "Nouvelle date de début"},
                "duration": {"type": "integer", "description": "Nouvelle durée"},
                "location": {"type": "string", "description": "Nouveau lieu"},
                "project_id": {"type": "string", "description": "Nouveau projet"},
                "person_ids": {"type": "array", "items": {"type": "string"}, "description": "Nouveaux participants"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Nouveaux tags"}
            },
            "required": ["event_id"]
        }
    ),
    Tool(
        name="delete_event",
        description="Supprimer un événement",
        inputSchema={
            "type": "object",
            "properties": {"event_id": {"type": "string", "description": "ID de l'événement à supprimer"}},
            "required": ["event_id"]
        }
    ),
    
    # === PROJETS ===
    Tool(
        name="create_project",
        description="Créer un nouveau projet",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nom du projet"},
                "description": {"type": "string", "description": "Description du projet"},
                "status": {"type": "string", "enum": ["active", "completed", "cancelled"], "description": "Statut du projet", "default": "active"},
                "color": {"type": "string", "description": "Couleur du projet"}
            },
            "required": ["name"]
        }
    ),
    Tool(
        name="search_projects",
        description="Rechercher des projets",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Terme de recherche"},
                "status": {"type": "string", "enum": ["active", "completed", "cancelled"], "description": "Filtrer par statut"},
                "limit": {"type": "integer", "description": "Nombre maximum de résultats", "default": 20}
            }
        }
    ),
    Tool(
        name="get_project",
        description="Récupérer un projet par son ID",
        inputSchema={
            "type": "object",
            "properties": {"project_id": {"type": "string", "description": "ID du projet"}},
            "required": ["project_id"]
        }
    ),
    Tool(
        name="update_project",
        description="Modifier un projet existant",
        inputSchema={
            "type": "object",
            "properties": {
                "project_id": {"type": "string", "description": "ID du projet à modifier"},
                "name": {"type": "string", "description": "Nouveau nom"},
                "description": {"type": "string", "description": "Nouvelle description"},
                "status": {"type": "string", "enum": ["active", "completed", "cancelled"], "description": "Nouveau statut"},
                "color": {"type": "string", "description": "Nouvelle couleur"}
            },
            "required": ["project_id"]
        }
    ),
    Tool(
        name="delete_project",
        description="Supprimer un projet",
        inputSchema={
            "type": "object",
            "properties": {"project_id": {"type": "string", "description": "ID du projet à supprimer"}},
            "required": ["project_id"]
        }
    ),
    
    # === PERSONNES ===
    Tool(
        name="create_person",
        description="Créer une nouvelle personne",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nom de la personne"},
                "email": {"type": "string", "description": "Email de la personne"},
                "role": {"type": "string", "description": "Rôle de la personne"},
                "company": {"type": "string", "description": "Entreprise de la personne"}
            },
            "required": ["name"]
        }
    ),
    Tool(
        name="search_people",
        description="Rechercher des personnes",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Terme de recherche"},
                "role": {"type": "string", "description": "Filtrer par rôle"},
                "company": {"type": "string", "description": "Filtrer par entreprise"},
                "limit": {"type": "integer", "description": "Nombre maximum de résultats", "default": 20}
            }
        }
    ),
    Tool(
        name="get_person",
        description="Récupérer une personne par son ID",
        inputSchema={
            "type": "object",
            "properties": {"person_id": {"type": "string", "description": "ID de la personne"}},
            "required": ["person_id"]
        }
    ),
    Tool(
        name="update_person",
        description="Modifier une personne existante",
        inputSchema={
            "type": "object",
            "properties": {
                "person_id": {"type": "string", "description": "ID de la personne à modifier"},
                "name": {"type": "string", "description": "Nouveau nom"},
                "email": {"type": "string", "description": "Nouvel email"},
                "role": {"type": "string", "description": "Nouveau rôle"},
                "company": {"type": "string", "description": "Nouvelle entreprise"}
            },
            "required": ["person_id"]
        }
    ),
    Tool(
        name="delete_person",
        description="Supprimer une personne",
        inputSchema={
            "type": "object",
            "properties": {"person_id": {"type": "string", "description": "ID de la personne à supprimer"}},
            "required": ["person_id"]
        }
    ),
    
    # === LIEUX ===
    Tool(
        name="create_location",
        description="Créer un nouveau lieu",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nom du lieu"},
                "address": {"type": "string", "description": "Adresse du lieu"},
                "city": {"type": "string", "description": "Ville du lieu"},
                "country": {"type": "string", "description": "Pays du lieu"}
            },
            "required": ["name"]
        }
    ),
    Tool(
        name="search_locations",
        description="Rechercher des lieux",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Terme de recherche"},
                "city": {"type": "string", "description": "Filtrer par ville"},
                "country": {"type": "string", "description": "Filtrer par pays"},
                "limit": {"type": "integer", "description": "Nombre maximum de résultats", "default": 20}
            }
        }
    ),
    Tool(
        name="get_location",
        description="Récupérer un lieu par son ID",
        inputSchema={
            "type": "object",
            "properties": {"location_id": {"type": "string", "description": "ID du lieu"}},
            "required": ["location_id"]
        }
    ),
    Tool(
        name="update_location",
        description="Modifier un lieu existant",
        inputSchema={
            "type": "object",
            "properties": {
                "location_id": {"type": "string", "description": "ID du lieu à modifier"},
                "name": {"type": "string", "description": "Nouveau nom"},
                "address": {"type": "string", "description": "Nouvelle adresse"},
                "city": {"type": "string", "description": "Nouvelle ville"},
                "country": {"type": "string", "description": "Nouveau pays"}
            },
            "required": ["location_id"]
        }
    ),
    Tool(
        name="delete_location",
        description="Supprimer un lieu",
        inputSchema={
            "type": "object",
            "properties": {"location_id": {"type": "string", "description": "ID du lieu à supprimer"}},
            "required": ["location_id"]
        }
    ),
    
    # === SYSTÈME ===
    Tool(
        name="get_current_datetime",
        description="Obtenir la date et l'heure actuelle",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="check_conflicts",
        description="Vérifier les conflits de planning",
        inputSchema={
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "format": "date-time", "description": "Date de début (format ISO)"},
                "duration": {"type": "integer", "description": "Durée en minutes", "default": 60},
                "location": {"type": "string", "description": "Lieu à vérifier"},
                "person_ids": {"type": "array", "items": {"type": "string"}, "description": "Liste des IDs des personnes à vérifier"}
            },
            "required": ["start_date"]
        }
    ),
    Tool(
        name="set_context_tasks",
        description="Définir le contexte des tâches à afficher",
        inputSchema={
            "type": "object",
            "properties": {
                "task_ids": {"type": "array", "items": {"type": "string"}, "description": "Liste des IDs des tâches à afficher"},
                "reason": {"type": "string", "description": "Raison du contexte"}
            },
            "required": ["task_ids"]
        }
    ),
    Tool(
        name="get_conversations",
        description="Récupérer les conversations récentes",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Nombre maximum de conversations", "default": 10}
            }
        }
    )
]

async def handle_tool_call(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Gérer les appels d'outils"""
    global task_tools, event_tools, entity_tools, system_tools
    
    try:
        logger.info(f"Appel de l'outil {tool_name} avec les arguments: {arguments}")
        
        # === TÂCHES ===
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
        
        # === ÉVÉNEMENTS ===
        elif tool_name == "create_event":
            result = await event_tools.create_event(**arguments)
        elif tool_name == "search_events":
            result = await event_tools.search_events(**arguments)
        elif tool_name == "get_event":
            result = await event_tools.get_event(**arguments)
        elif tool_name == "update_event":
            result = await event_tools.update_event(**arguments)
        elif tool_name == "delete_event":
            result = await event_tools.delete_event(**arguments)
        
        # === PROJETS ===
        elif tool_name == "create_project":
            result = await entity_tools.create_project(**arguments)
        elif tool_name == "search_projects":
            result = await entity_tools.search_projects(**arguments)
        elif tool_name == "get_project":
            result = await entity_tools.get_project(**arguments)
        elif tool_name == "update_project":
            result = await entity_tools.update_project(**arguments)
        elif tool_name == "delete_project":
            result = await entity_tools.delete_project(**arguments)
        
        # === PERSONNES ===
        elif tool_name == "create_person":
            result = await entity_tools.create_person(**arguments)
        elif tool_name == "search_people":
            result = await entity_tools.search_people(**arguments)
        elif tool_name == "get_person":
            result = await entity_tools.get_person(**arguments)
        elif tool_name == "update_person":
            result = await entity_tools.update_person(**arguments)
        elif tool_name == "delete_person":
            result = await entity_tools.delete_person(**arguments)
        
        # === LIEUX ===
        elif tool_name == "create_location":
            result = await entity_tools.create_location(**arguments)
        elif tool_name == "search_locations":
            result = await entity_tools.search_locations(**arguments)
        elif tool_name == "get_location":
            result = await entity_tools.get_location(**arguments)
        elif tool_name == "update_location":
            result = await entity_tools.update_location(**arguments)
        elif tool_name == "delete_location":
            result = await entity_tools.delete_location(**arguments)
        
        # === SYSTÈME ===
        elif tool_name == "get_current_datetime":
            result = await system_tools.get_current_datetime()
        elif tool_name == "check_conflicts":
            result = await system_tools.check_conflicts(**arguments)
        elif tool_name == "set_context_tasks":
            result = await system_tools.set_context_tasks(**arguments)
        elif tool_name == "get_conversations":
            result = await system_tools.get_conversations(**arguments)
        
        else:
            result = {"success": False, "error": f"Outil inconnu: {tool_name}"}
        
        logger.info(f"Résultat de {tool_name}: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Erreur dans {tool_name}: {e}")
        return {"success": False, "error": str(e)}

async def main():
    """Fonction principale"""
    global weaviate_client, task_tools, event_tools, entity_tools, system_tools
    
    try:
        # Charger la configuration
        config = MCPConfig()
        logger.info("=== Démarrage du serveur MCP Weaviate (Complet) ===")
        logger.info(f"Configuration: {config.to_dict()}")
        
        # Initialiser le client Weaviate
        weaviate_client = WeaviateClient(config.weaviate_url, config.weaviate_api_key)
        
        # Initialiser tous les outils
        task_tools = TaskTools(weaviate_client)
        event_tools = EventTools(weaviate_client)
        entity_tools = EntityTools(weaviate_client)
        system_tools = SystemTools(weaviate_client)
        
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
