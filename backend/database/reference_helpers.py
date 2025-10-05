"""
Helpers pour enrichir automatiquement les objets avec leurs références Weaviate
"""
from typing import Dict, Any, Optional, List
from weaviate.classes.query import QueryReference


def get_task_references():
    """Définit les références à récupérer pour les tâches"""
    return [
        QueryReference(
            link_on="project",
            return_properties=["name", "description", "status", "color"]
        ),
        QueryReference(
            link_on="persons",
            return_properties=["name", "email", "role", "company"]
        ),
        QueryReference(
            link_on="locationRef",
            return_properties=["name", "address", "city", "country"]
        )
    ]


def get_event_references():
    """Définit les références à récupérer pour les événements"""
    return [
        QueryReference(
            link_on="project",
            return_properties=["name", "description", "status", "color"]
        ),
        QueryReference(
            link_on="participants",
            return_properties=["name", "email", "role", "company"]
        ),
        QueryReference(
            link_on="locationRef",
            return_properties=["name", "address", "city", "country"]
        )
    ]


def enrich_task_with_references(task_obj) -> Dict[str, Any]:
    """
    Enrichit un objet Task avec ses références
    
    Args:
        task_obj: Objet Weaviate Task avec références chargées
    
    Returns:
        Dict avec les propriétés + références enrichies
    """
    task = {
        "id": str(task_obj.uuid),
        "title": task_obj.properties.get("title"),
        "description": task_obj.properties.get("description"),
        "status": task_obj.properties.get("status"),
        "priority": task_obj.properties.get("priority"),
        "due_date": task_obj.properties.get("due_date"),
        "created_at": task_obj.properties.get("created_at"),
        "updated_at": task_obj.properties.get("updated_at"),
        "tags": task_obj.properties.get("tags", []),
        "context": task_obj.properties.get("context"),
        "location": task_obj.properties.get("location"),
        "is_recurring": task_obj.properties.get("is_recurring", False),
        "recurrence_rule": task_obj.properties.get("recurrence_rule"),
        
        # Anciens champs (compatibilité)
        "project_id": task_obj.properties.get("project_id"),
        "person_ids": task_obj.properties.get("person_ids", []),
        "location_id": task_obj.properties.get("location_id"),
    }
    
    # Enrichir avec les références si présentes
    if hasattr(task_obj, 'references') and task_obj.references:
        # Projet
        if task_obj.references.get("project"):
            proj_objs = task_obj.references["project"].objects
            if proj_objs and len(proj_objs) > 0:
                proj = proj_objs[0]
                task["project"] = {
                    "id": str(proj.uuid),
                    "name": proj.properties.get("name"),
                    "description": proj.properties.get("description"),
                    "status": proj.properties.get("status"),
                    "color": proj.properties.get("color")
                }
        
        # Personnes
        if task_obj.references.get("persons"):
            pers_objs = task_obj.references["persons"].objects
            if pers_objs:
                task["persons"] = [
                    {
                        "id": str(p.uuid),
                        "name": p.properties.get("name"),
                        "email": p.properties.get("email"),
                        "role": p.properties.get("role"),
                        "company": p.properties.get("company")
                    }
                    for p in pers_objs
                ]
        
        # Lieu
        if task_obj.references.get("locationRef"):
            loc_objs = task_obj.references["locationRef"].objects
            if loc_objs and len(loc_objs) > 0:
                loc = loc_objs[0]
                task["locationRef"] = {
                    "id": str(loc.uuid),
                    "name": loc.properties.get("name"),
                    "address": loc.properties.get("address"),
                    "city": loc.properties.get("city"),
                    "country": loc.properties.get("country")
                }
    
    return task


def enrich_event_with_references(event_obj) -> Dict[str, Any]:
    """
    Enrichit un objet Event avec ses références
    
    Args:
        event_obj: Objet Weaviate Event avec références chargées
    
    Returns:
        Dict avec les propriétés + références enrichies
    """
    event = {
        "id": str(event_obj.uuid),
        "title": event_obj.properties.get("title"),
        "description": event_obj.properties.get("description"),
        "event_type": event_obj.properties.get("event_type"),
        "start_date": event_obj.properties.get("start_date"),
        "end_date": event_obj.properties.get("end_date"),
        "duration_minutes": event_obj.properties.get("duration_minutes"),
        "organizer": event_obj.properties.get("organizer"),
        "status": event_obj.properties.get("status"),
        "is_recurring": event_obj.properties.get("is_recurring", False),
        "recurrence_rule": event_obj.properties.get("recurrence_rule"),
        "notes": event_obj.properties.get("notes"),
        "tags": event_obj.properties.get("tags", []),
        "created_at": event_obj.properties.get("created_at"),
        "updated_at": event_obj.properties.get("updated_at"),
        
        # Anciens champs (compatibilité)
        "location": event_obj.properties.get("location"),
        "location_id": event_obj.properties.get("location_id"),
        "project_id": event_obj.properties.get("project_id"),
        "person_ids": event_obj.properties.get("person_ids", []),
    }
    
    # Enrichir avec les références si présentes
    if hasattr(event_obj, 'references') and event_obj.references:
        # Projet
        if event_obj.references.get("project"):
            proj_objs = event_obj.references["project"].objects
            if proj_objs and len(proj_objs) > 0:
                proj = proj_objs[0]
                event["project"] = {
                    "id": str(proj.uuid),
                    "name": proj.properties.get("name"),
                    "description": proj.properties.get("description"),
                    "status": proj.properties.get("status"),
                    "color": proj.properties.get("color")
                }
                # Aussi mettre à jour project_name pour compatibilité
                event["project_name"] = proj.properties.get("name")
        
        # Participants
        if event_obj.references.get("participants"):
            part_objs = event_obj.references["participants"].objects
            if part_objs:
                event["participants"] = [
                    {
                        "id": str(p.uuid),
                        "name": p.properties.get("name"),
                        "email": p.properties.get("email"),
                        "role": p.properties.get("role"),
                        "company": p.properties.get("company")
                    }
                    for p in part_objs
                ]
        
        # Lieu
        if event_obj.references.get("locationRef"):
            loc_objs = event_obj.references["locationRef"].objects
            if loc_objs and len(loc_objs) > 0:
                loc = loc_objs[0]
                event["locationRef"] = {
                    "id": str(loc.uuid),
                    "name": loc.properties.get("name"),
                    "address": loc.properties.get("address"),
                    "city": loc.properties.get("city"),
                    "country": loc.properties.get("country")
                }
    
    return event
