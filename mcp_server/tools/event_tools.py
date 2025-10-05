from typing import Dict, Any, List, Optional
from .weaviate_client import WeaviateClient

class EventTools:
    """Outils MCP pour la gestion des événements"""
    
    def __init__(self, weaviate_client: WeaviateClient):
        self.weaviate_client = weaviate_client
    
    async def create_event(
        self,
        title: str,
        description: str = "",
        start_date: str = None,
        duration: int = 60,
        location: Optional[str] = None,
        project_id: Optional[str] = None,
        person_ids: Optional[List[str]] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Créer un nouvel événement
        
        Args:
            title: Titre de l'événement (requis)
            description: Description de l'événement
            start_date: Date de début (format ISO)
            duration: Durée en minutes
            location: Lieu de l'événement
            project_id: ID du projet associé
            person_ids: Liste des IDs des participants
            tags: Liste des tags
        
        Returns:
            dict: Résultat de la création
        """
        event_data = {
            "title": title,
            "description": description,
            "duration": duration
        }
        
        if start_date:
            event_data["start_date"] = start_date
        if location:
            event_data["location"] = location
        if project_id:
            event_data["project_id"] = project_id
        if person_ids:
            event_data["person_ids"] = person_ids
        if tags:
            event_data["tags"] = tags
        
        result = await self.weaviate_client.create_event(event_data)
        
        if result.get("success", False):
            return {
                "success": True,
                "event_id": result.get("id"),
                "message": "Événement créé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def search_events(
        self,
        query: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        project_id: Optional[str] = None,
        location: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Rechercher des événements
        
        Args:
            query: Terme de recherche
            start_date: Date de début (format ISO)
            end_date: Date de fin (format ISO)
            project_id: Filtrer par projet
            location: Filtrer par lieu
            limit: Nombre maximum de résultats
        
        Returns:
            dict: Liste des événements trouvés
        """
        filters = {"limit": limit}
        
        if query:
            filters["query"] = query
        if start_date:
            filters["start_date"] = start_date
        if end_date:
            filters["end_date"] = end_date
        if project_id:
            filters["project_id"] = project_id
        if location:
            filters["location"] = location
        
        events = await self.weaviate_client.search_events(filters)
        
        return {
            "success": True,
            "events": events,
            "count": len(events)
        }
    
    async def get_event(self, event_id: str) -> Dict[str, Any]:
        """
        Récupérer un événement par ID
        
        Args:
            event_id: ID de l'événement
        
        Returns:
            dict: Détails de l'événement
        """
        event = await self.weaviate_client.get_event_by_id(event_id)
        
        if event:
            return {
                "success": True,
                "event": event
            }
        else:
            return {
                "success": False,
                "error": "Événement non trouvé"
            }
    
    async def update_event(
        self,
        event_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        start_date: Optional[str] = None,
        duration: Optional[int] = None,
        location: Optional[str] = None,
        project_id: Optional[str] = None,
        person_ids: Optional[List[str]] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Modifier un événement
        
        Args:
            event_id: ID de l'événement à modifier
            title: Nouveau titre
            description: Nouvelle description
            start_date: Nouvelle date de début
            duration: Nouvelle durée
            location: Nouveau lieu
            project_id: Nouveau projet
            person_ids: Nouveaux participants
            tags: Nouveaux tags
        
        Returns:
            dict: Résultat de la modification
        """
        updates = {}
        
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if start_date is not None:
            updates["start_date"] = start_date
        if duration is not None:
            updates["duration"] = duration
        if location is not None:
            updates["location"] = location
        if project_id is not None:
            updates["project_id"] = project_id
        if person_ids is not None:
            updates["person_ids"] = person_ids
        if tags is not None:
            updates["tags"] = tags
        
        if not updates:
            return {
                "success": False,
                "error": "Aucune modification spécifiée"
            }
        
        result = await self.weaviate_client.update_event(event_id, updates)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Événement modifié avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
    
    async def delete_event(self, event_id: str) -> Dict[str, Any]:
        """
        Supprimer un événement
        
        Args:
            event_id: ID de l'événement à supprimer
        
        Returns:
            dict: Résultat de la suppression
        """
        result = await self.weaviate_client.delete_event(event_id)
        
        if result.get("success", False):
            return {
                "success": True,
                "message": "Événement supprimé avec succès"
            }
        else:
            return {
                "success": False,
                "error": result.get("error", "Erreur inconnue")
            }
