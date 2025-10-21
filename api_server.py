#!/usr/bin/env python3
"""
API Server FastAPI pour l'interface web
Expose les fonctionnalités de l'assistant via HTTP
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import time
import json

from backend.config import Config
from backend.database.weaviate_client import WeaviateClient
from backend.tools.task_tools import TaskTools
from backend.tools.entity_tools import EntityTools
from backend.tools.system_tools import SystemTools
from backend.tools.context_tools import ContextTools
from backend.tools.event_tools import EventTools
from backend.tools.mindmap_tools import MindmapTools
from backend.assistant.claude_client import ClaudeClient
from backend.assistant.conversation import ConversationManager
from backend.utils.debug_collector import DebugCollector, DebugLogHandler
from backend.logging_config import setup_logging
import logging

# Configurer le logging au démarrage
setup_logging(level=logging.INFO)

# Initialiser l'app FastAPI
app = FastAPI(title="Weaviate Assistant API", version="1.0.0")

# CORS pour le frontend local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Clients globaux (initialisés au démarrage)
weaviate_client = None
claude_client = None
conversation_manager = None
context_tools = None  # Outils de gestion du contexte


@app.on_event("startup")
async def startup_event():
    """Initialise les clients au démarrage"""
    global weaviate_client, claude_client, conversation_manager, context_tools
    
    print("🚀 Démarrage de l'API...")
    Config.validate()
    
    weaviate_client = WeaviateClient()
    task_tools = TaskTools(weaviate_client)
    entity_tools = EntityTools(weaviate_client)
    system_tools = SystemTools()
    context_tools = ContextTools(weaviate_client)  # Outils de contexte
    event_tools = EventTools(weaviate_client)  # Outils d'événements
    mindmap_tools = MindmapTools(weaviate_client)  # Outils de mindmaps
    
    # Note: le debug_collector sera créé par requête
    claude_client = ClaudeClient(task_tools, entity_tools, system_tools, context_tools, event_tools, mindmap_tools)
    conversation_manager = ConversationManager(weaviate_client)
    
    print("✅ API prête !")


@app.on_event("shutdown")
async def shutdown_event():
    """Ferme les connexions proprement"""
    if weaviate_client:
        weaviate_client.close()


# ===== MODELS =====

class ReferenceItem(BaseModel):
    type: str  # 'task', 'event', 'project', 'person', 'location'
    id: str
    label: str
    data: Optional[dict] = None

class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = ""
    references: Optional[List[ReferenceItem]] = []




class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    priority: str = "normal"
    location: Optional[str] = None
    project_id: Optional[str] = None
    person_ids: Optional[List[str]] = []
    tags: Optional[List[str]] = []


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[str] = None
    project_id: Optional[str] = None
    person_ids: Optional[List[str]] = None
    location: Optional[str] = None
    location_id: Optional[str] = None
    tags: Optional[List[str]] = None
    context: Optional[str] = None


class ProjectCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "active"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    tags: Optional[List[str]] = []


class PersonCreateRequest(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = []


class LocationCreateRequest(BaseModel):
    name: str
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    is_favorite: bool = False
    notes: Optional[str] = None

class EventCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    start_date: Optional[str] = None
    duration: int = 60
    location: Optional[str] = None
    project_id: Optional[str] = None
    person_ids: Optional[List[str]] = None
    tags: Optional[List[str]] = []


# ===== ROUTES =====

@app.get("/")
async def root():
    """Health check"""
    return {"status": "ok", "message": "Weaviate Assistant API"}


def load_reference_details(ref: ReferenceItem) -> dict:
    """Charge les détails complets d'une référence depuis Weaviate"""
    try:
        if ref.type == 'task':
            task = weaviate_client.get_task_by_id(ref.id)
            return task if task else {'error': 'Task not found'}
        elif ref.type == 'event':
            event = weaviate_client.get_event_by_id(ref.id)
            return event if event else {'error': 'Event not found'}
        elif ref.type == 'project':
            project = weaviate_client.get_project_by_id(ref.id)
            return project if project else {'error': 'Project not found'}
        elif ref.type == 'person':
            person = weaviate_client.get_person_by_id(ref.id)
            return person if person else {'error': 'Person not found'}
        elif ref.type == 'location':
            location = weaviate_client.get_location_by_id(ref.id)
            return location if location else {'error': 'Location not found'}
        else:
            return {'error': f'Unknown type: {ref.type}'}
    except Exception as e:
        return {'error': str(e)}


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Envoie un message à l'assistant et reçoit une réponse
    """
    # Créer un collecteur de debug pour cette requête
    debug = DebugCollector()
    
    # Configurer un handler pour capturer les logs Python
    logger = logging.getLogger('backend')
    debug_handler = DebugLogHandler(debug)
    debug_handler.setLevel(logging.DEBUG)
    logger.addHandler(debug_handler)
    
    try:
        debug.add_log('info', '📨 Début du traitement du message')
        debug.add_log('info', f'Message utilisateur: "{request.message}"')
        
        # Charger les détails des références si présentes
        enriched_references = []
        if request.references:
            debug.add_log('info', f'📎 Chargement de {len(request.references)} références contextuelles')
            for ref in request.references:
                details = load_reference_details(ref)
                enriched_references.append({
                    'type': ref.type,
                    'id': ref.id,
                    'label': ref.label,
                    'data': details
                })
                debug.add_log('info', f'  - {ref.type}: {ref.label}')
        
        # Créer un client Claude temporaire avec le debug collector
        temp_claude = ClaudeClient(
            claude_client.task_tools,
            claude_client.entity_tools,
            claude_client.system_tools,
            claude_client.context_tools,  # Utiliser les mêmes context_tools
            claude_client.event_tools,  # Utiliser les mêmes event_tools
            claude_client.mindmap_tools,  # Utiliser les mêmes mindmap_tools
            debug_collector=debug
        )
        
        # Copier l'historique de conversation
        temp_claude.conversation_history = claude_client.conversation_history.copy()
        temp_claude.last_task_id = claude_client.last_task_id
        temp_claude.last_task_title = claude_client.last_task_title
        
        debug.add_log('info', '🤖 Appel de Claude API...')
        
        # Envoyer le message avec les références
        response = temp_claude.send_message(request.message, context_references=enriched_references)
        
        debug.add_log('info', '✅ Réponse de Claude reçue')
        
        # Synchroniser l'historique
        claude_client.conversation_history = temp_claude.conversation_history
        claude_client.last_task_id = temp_claude.last_task_id
        claude_client.last_task_title = temp_claude.last_task_title
        
        # Sauvegarder la conversation
        debug.add_log('info', '💾 Sauvegarde dans Weaviate...')
        conversation_manager.save_exchange(
            user_message=request.message,
            assistant_message=response
        )
        debug.add_log('info', 'Conversation sauvegardée')
        
        # Récupérer les tâches du contexte (définies par Claude via set_context_tasks)
        debug.add_log('info', '📋 Récupération des tâches du contexte...')
        tasks_context = context_tools.get_context_tasks()
        task_ids = context_tools.context_task_ids
        context_reason = context_tools.get_context_reason()
        debug.add_log('info', f'{len(tasks_context)} tâches dans le contexte: {task_ids}')
        
        # Extraire les tools utilisés
        tools_used = [call['tool_name'] for call in debug.tool_calls]
        
        return {
            "response": response,
            "tasks": tasks_context,  # Tâches définies par Claude
            "events": [],  # TODO: Implémenter set_context_events
            "task_ids": task_ids,  # IDs des tâches du contexte
            "context_reason": context_reason,  # Raison du contexte (ex: "tâches du jour")
            "tools_used": tools_used,
            "saved": True,
            "debug": debug.to_dict()
        }
            
    except Exception as e:
        debug.add_log('error', f'❌ Erreur fatale: {str(e)}')
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Retirer le handler de debug
        logger.removeHandler(debug_handler)


@app.get("/api/tasks")
async def get_tasks(
    query: Optional[str] = None,
    status: Optional[str] = "todo",
    priority: Optional[str] = None,
    project_id: Optional[str] = None,
    person_id: Optional[str] = None,
    location_id: Optional[str] = None,
    limit: int = 50
):
    """Récupère la liste des tâches avec filtres"""
    try:
        # Préparer les filtres
        filters = {}
        if status and status != "all":
            filters['status'] = status
        if priority:
            filters['priority'] = priority
        if project_id:
            filters['project_id'] = project_id
        
        # Recherche avec query ou simple filtrage
        tasks = weaviate_client.search_tasks(
            query=query,
            limit=limit,
            **filters
        )
        
        # Filtrage post-requête pour person_id et location_id
        # (car pas encore implémenté dans search_tasks)
        if person_id:
            tasks = [t for t in tasks if person_id in (t.get('person_ids') or [])]
        if location_id:
            tasks = [t for t in tasks if t.get('location_id') == location_id]
        
        return {"tasks": tasks, "count": len(tasks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/tasks")
async def create_task(request: TaskCreateRequest):
    """Crée une nouvelle tâche"""
    try:
        from backend.utils.date_parser import DateParser
        date_parser = DateParser()
        
        due_date = None
        if request.due_date:
            due_date = date_parser.parse(request.due_date)
        
        task_id = weaviate_client.create_task(
            title=request.title,
            description=request.description,
            due_date=due_date,
            priority=request.priority,
            location=request.location,
            project_id=request.project_id,
            person_ids=request.person_ids,
            tags=request.tags
        )
        
        task = weaviate_client.get_task_by_id(task_id)
        return {"task": task, "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tasks/{task_id}")
async def get_task(task_id: str):
    """Récupère une tâche par son ID"""
    try:
        task = weaviate_client.get_task_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Tâche non trouvée")
        return task
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/tasks/{task_id}")
async def update_task(task_id: str, request: TaskUpdateRequest):
    """Met à jour une tâche"""
    try:
        updates = request.dict(exclude_unset=True)
        weaviate_client.update_task(task_id, updates)
        task = weaviate_client.get_task_by_id(task_id)
        return task
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    """Supprime une tâche"""
    try:
        weaviate_client.delete_task(task_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects")
async def get_projects(status: Optional[str] = None, limit: int = 50):
    """Récupère la liste des projets (tous par défaut)"""
    try:
        projects = weaviate_client.search_projects(status=status, limit=limit)
        return {"projects": projects, "count": len(projects)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects")
async def create_project(request: ProjectCreateRequest):
    """Crée un nouveau projet"""
    try:
        project_id = weaviate_client.create_project(
            name=request.name,
            description=request.description,
            status=request.status,
            start_date=request.start_date,
            end_date=request.end_date,
            tags=request.tags
        )
        project = weaviate_client.get_project_by_id(project_id)
        return project
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """Récupère un projet par son ID"""
    try:
        project = weaviate_client.get_project_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Projet non trouvé")
        return project
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/projects/{project_id}")
async def update_project(project_id: str, updates: dict):
    """Met à jour un projet"""
    try:
        weaviate_client.update_project(project_id, updates)
        project = weaviate_client.get_project_by_id(project_id)
        return project
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/projects/{project_id}")
async def delete_project(project_id: str):
    """Supprime un projet"""
    try:
        weaviate_client.delete_project(project_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/people")
async def get_people(limit: int = 50):
    """Récupère la liste des personnes"""
    try:
        people = weaviate_client.search_people(limit=limit)
        return {"people": people, "count": len(people)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/people")
async def create_person(request: PersonCreateRequest):
    """Crée une nouvelle personne"""
    try:
        person_id = weaviate_client.create_person(
            name=request.name,
            email=request.email,
            phone=request.phone,
            role=request.role,
            company=request.company,
            notes=request.notes,
            tags=request.tags
        )
        person = weaviate_client.get_person_by_id(person_id)
        return person
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/people/{person_id}")
async def get_person(person_id: str):
    """Récupère une personne par son ID"""
    try:
        person = weaviate_client.get_person_by_id(person_id)
        if not person:
            raise HTTPException(status_code=404, detail="Personne non trouvée")
        return person
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/people/{person_id}")
async def update_person(person_id: str, updates: dict):
    """Met à jour une personne"""
    try:
        weaviate_client.update_person(person_id, updates)
        person = weaviate_client.get_person_by_id(person_id)
        return person
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/people/{person_id}")
async def delete_person(person_id: str):
    """Supprime une personne"""
    try:
        weaviate_client.delete_person(person_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/locations")
async def get_locations(is_favorite: Optional[bool] = None, limit: int = 50):
    """Récupère la liste des lieux"""
    try:
        locations = weaviate_client.search_locations(
            is_favorite=is_favorite,
            limit=limit
        )
        return {"locations": locations, "count": len(locations)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/locations")
async def create_location(request: LocationCreateRequest):
    """Crée un nouveau lieu"""
    try:
        location_id = weaviate_client.create_location(
            name=request.name,
            address=request.address,
            city=request.city,
            country=request.country,
            is_favorite=request.is_favorite,
            notes=request.notes,
            tags=request.tags
        )
        location = weaviate_client.get_location_by_id(location_id)
        return location
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/events")
async def create_event(request: EventCreateRequest):
    """Crée un nouvel événement"""
    try:
        from backend.utils.date_parser import DateParser
        date_parser = DateParser()
        
        start_date = None
        if request.start_date:
            start_date = date_parser.parse(request.start_date)
        
        event_id = weaviate_client.create_event(
            title=request.title,
            description=request.description,
            start_date=start_date,
            duration=request.duration,
            location=request.location,
            project_id=request.project_id,
            person_ids=request.person_ids,
            tags=request.tags
        )
        event = weaviate_client.get_event_by_id(event_id)
        return event
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ✨ NOUVEAU : Endpoint pour exécuter les tools directement
@app.post("/api/tools/execute")
async def execute_tool(request: dict):
    """Exécute un tool directement (comme Claude le fait)"""
    try:
        tool_name = request.get("tool_name")
        tool_input = request.get("tool_input", {})
        
        if not tool_name:
            raise HTTPException(status_code=400, detail="tool_name requis")
        
        # Initialiser les tools (comme dans ClaudeClient)
        task_tools = TaskTools(weaviate_client)
        entity_tools = EntityTools(weaviate_client)
        system_tools = SystemTools()
        context_tools = ContextTools(weaviate_client)
        event_tools = EventTools(weaviate_client)
        mindmap_tools = MindmapTools(weaviate_client)
        
        # Router vers le bon tool (même logique que ClaudeClient)
        if tool_name in ["create_task", "search_tasks", "update_task", "delete_task"]:
            result = task_tools.execute_tool(tool_name, tool_input)
        elif tool_name in ["create_event", "search_events", "update_event", "delete_event"]:
            result = event_tools.execute_tool(tool_name, tool_input)
        elif tool_name in ["create_project", "search_projects", "create_person", "search_people", 
                           "create_location", "search_locations", "check_conflicts"]:
            result = entity_tools.execute_tool(tool_name, tool_input)
        elif tool_name in ["create_mindmap", "search_mindmaps", "get_mindmap", "update_mindmap", "delete_mindmap"]:
            result = mindmap_tools.execute_tool(tool_name, tool_input)
        elif tool_name in ["set_context_tasks"]:
            result = context_tools.execute_tool(tool_name, tool_input)
        else:
            result = system_tools.execute_tool(tool_name, tool_input)
        
        return result
        
    except Exception as e:
        print(f"Erreur exécution tool {tool_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/locations/{location_id}")
async def get_location(location_id: str):
    """Récupère un lieu par son ID"""
    try:
        location = weaviate_client.get_location_by_id(location_id)
        if not location:
            raise HTTPException(status_code=404, detail="Lieu non trouvé")
        return location
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/locations/{location_id}")
async def update_location(location_id: str, updates: dict):
    """Met à jour un lieu"""
    try:
        weaviate_client.update_location(location_id, updates)
        location = weaviate_client.get_location_by_id(location_id)
        return location
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/locations/{location_id}")
async def delete_location(location_id: str):
    """Supprime un lieu"""
    try:
        weaviate_client.delete_location(location_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/events")
async def get_events(
    query: Optional[str] = None,
    event_type: Optional[str] = None,
    status: Optional[str] = "confirmed",
    start_date_from: Optional[str] = None,
    start_date_to: Optional[str] = None,
    project_id: Optional[str] = None,
    location_id: Optional[str] = None,
    limit: int = 50
):
    """Récupère la liste des événements avec filtres"""
    try:
        from datetime import datetime
        
        # Parser les dates si fournies
        parsed_start_from = None
        parsed_start_to = None
        
        if start_date_from:
            parsed_start_from = datetime.fromisoformat(start_date_from.replace('Z', '+00:00'))
        if start_date_to:
            parsed_start_to = datetime.fromisoformat(start_date_to.replace('Z', '+00:00'))
        
        # Rechercher les événements
        events = weaviate_client.search_events(
            query=query,
            event_type=event_type,
            status=status,
            start_date_from=parsed_start_from,
            start_date_to=parsed_start_to,
            project_id=project_id,
            location_id=location_id,
            limit=limit
        )
        
        return {"events": events, "count": len(events)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/events/{event_id}")
async def get_event(event_id: str):
    """Récupère un événement par son ID"""
    try:
        event = weaviate_client.get_event_by_id(event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Événement non trouvé")
        return event
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/events/{event_id}")
async def update_event(event_id: str, updates: dict):
    """Met à jour un événement"""
    try:
        weaviate_client.update_event(event_id, updates)
        event = weaviate_client.get_event_by_id(event_id)
        return event
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/conversations")
async def get_conversations(limit: int = 20):
    """Récupère l'historique des conversations récentes"""
    try:
        conversations = conversation_manager.get_recent_context(limit=limit)
        return {"conversations": conversations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# === MINDMAPS ===

@app.get("/api/mindmaps")
async def get_mindmaps(query: str = "", limit: int = 20):
    """Récupère la liste des mindmaps"""
    try:
        mindmaps = weaviate_client.search_mindmaps(query=query, limit=limit)
        return {"mindmaps": mindmaps}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/mindmaps/{mindmap_id}")
async def get_mindmap(mindmap_id: str):
    """Récupère une mindmap spécifique"""
    try:
        mindmap = weaviate_client.get_mindmap_by_id(mindmap_id)
        if not mindmap:
            raise HTTPException(status_code=404, detail="Mindmap non trouvée")
        return mindmap
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class MindmapCreateRequest(BaseModel):
    title: str
    description: str = ""
    mindmap_data: dict = {"nodes": [], "links": []}

@app.post("/api/mindmaps")
async def create_mindmap(request: MindmapCreateRequest):
    """Crée une nouvelle mindmap"""
    try:
        mindmap_id = weaviate_client.create_mindmap(
            title=request.title,
            description=request.description,
            mindmap_data=request.mindmap_data
        )
        mindmap = weaviate_client.get_mindmap_by_id(mindmap_id)
        return mindmap
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class MindmapUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    mindmap_data: Optional[dict] = None

@app.patch("/api/mindmaps/{mindmap_id}")
async def update_mindmap(mindmap_id: str, request: MindmapUpdateRequest):
    """Met à jour une mindmap"""
    try:
        updates = request.dict(exclude_unset=True)
        mindmap = weaviate_client.update_mindmap(mindmap_id, updates)
        return mindmap
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/mindmaps/{mindmap_id}")
async def delete_mindmap(mindmap_id: str):
    """Supprime une mindmap"""
    try:
        success = weaviate_client.delete_mindmap(mindmap_id)
        if not success:
            raise HTTPException(status_code=404, detail="Mindmap non trouvée")
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
